from django.contrib.auth import authenticate,login,logout,get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render,redirect,get_object_or_404
from django.http import HttpResponseForbidden,Http404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.conf import settings
from django.middleware.csrf import get_token
from django.db.models import Sum
from bson import ObjectId
from bson.errors import InvalidId
from .models import Orden,Consumo,Vehiculo
from .forms import OrdenForm,CierreForm,RevisionForm
from . import services as s

def page(request,title,**context):
    # Django conserva la validación, permisos y lógica; React solo presenta los datos.
    user=request.user
    ui={'title':title,'csrf':get_token(request),'username':user.username if user.is_authenticated else '',
        'admin':user.is_superuser,'staff':user.is_staff,'canCreate':user.is_authenticated and role(user,'Recepcion'),
        'messages':[{'text':str(m),'level':m.tags} for m in messages.get_messages(request)],
        'kind':'login' if context.get('login_form') else 'otp' if context.get('otp_form') else 'home' if context.get('home') else 'order' if context.get('order') else 'revisions' if 'revisions' in context else 'dashboard' if context.get('dashboard') else 'new'}
    def order_data(o):
        return {'id':o.pk,'vehicle':str(o.vehiculo),'fault':o.averia,'mechanic':o.mecanico.username,'closed':o.cerrada,'hours':str(o.horas)}
    if 'stock' in context:
        ui.update(stock=context['stock'],hit=context['hit'],ms=context['ms'],q=context['q'],orders=[order_data(o) for o in context['orders']])
        ui['totalParts']=context['total_parts']; ui['lowParts']=context['low_parts']
    if context.get('order'):
        o=context['order']; ui.update(order=order_data(o),consumos=[{'name':str(c.pieza),'qty':c.cantidad} for c in o.consumos.all()],history=[order_data(h) for h in context['history']],recommendations=context['recommendations'])
    if 'revisions' in context: ui['revisions']=context['revisions']
    if context.get('dashboard'): ui.update(metrics=context['metrics'],consumption=list(context['consumption']),hours=list(context['hours']))
    if context.get('form') is not None: ui['formHtml']=str(context['form'].as_p())
    if context.get('demo_code'): ui['demoCode']=context['demo_code']
    return render(request,'page.html',{'title':title,'ui':ui})
def role(user,name): return user.is_superuser or user.groups.filter(name=name).exists()
def login_view(request):
    if request.method=='POST':
        user=authenticate(request,username=request.POST.get('username'),password=request.POST.get('password'))
        if user:
            request.session.cycle_key(); request.session['pending']=user.pk
            code=s.create_otp(user.pk)
            if settings.DEMO_OTP:
                print(f'OTP DEMO {user.username}: {code}',flush=True)
                # Solo en modo demo: el código también se muestra en la pantalla de verificación.
                request.session['demo_otp']=code
            else: raise RuntimeError('Configurar canal OTP antes de uso real')
            return redirect('otp')
        messages.error(request,'Credenciales incorrectas')
    return page(request,'Acceso',login_form=True)
def otp(request):
    uid=request.session.get('pending')
    if not uid: return redirect('login')
    if request.method=='POST':
        if s.verify_otp(uid,request.POST.get('code','')):
            user=get_user_model().objects.get(pk=uid,is_active=True); request.session.pop('pending',None); request.session.pop('demo_otp',None); login(request,user); s.event(user,'login'); return redirect('home')
        messages.error(request,'Código incorrecto, caducado o bloqueado. Vuelve a iniciar sesión si agotaste los intentos.')
    demo_code=request.session.get('demo_otp') if settings.DEMO_OTP else None
    return page(request,'Verificación OTP',otp_form=True,demo_code=demo_code)
@login_required
@require_POST
def logout_view(request): logout(request); return redirect('login')
@login_required
def home(request):
    data,hit,ms=s.stock_list(); s.event(request.user,'consultar_stock',cache_hit=hit)
    total_parts=len(data); low_parts=sum(p['stock']<=p['minimo'] for p in data)
    q=request.GET.get('q','').strip().lower(); data=[p for p in data if q in p['nombre'].lower()]
    orders=Orden.objects.select_related('vehiculo','mecanico').order_by('-id')
    return page(request,'Panel del taller',stock=data,hit=hit,ms=ms,orders=orders,q=q,home=True,total_parts=total_parts,low_parts=low_parts)
@login_required
def new_order(request):
    if not role(request.user,'Recepcion'): return HttpResponseForbidden('Solo recepción o administración')
    form=OrdenForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        o=form.save(); s.event(request.user,'crear_orden',orden_id=o.pk); return redirect('order',pk=o.pk)
    return page(request,'Nueva orden',form=form)
@login_required
def order(request,pk):
    o=get_object_or_404(Orden.objects.select_related('vehiculo','mecanico'),pk=pk)
    allowed=request.user.is_superuser or (role(request.user,'Mecanico') and o.mecanico_id==request.user.pk)
    form=CierreForm(request.POST or None)
    if request.method=='POST':
        if not allowed: return HttpResponseForbidden('No puedes cerrar esta orden')
        if form.is_valid():
            try: s.close_order(o.pk,form.cleaned_data['pieza'].pk,form.cleaned_data['cantidad'],form.cleaned_data['horas'],request.user)
            except ValueError as exc: form.add_error(None,str(exc))
            else: messages.success(request,'Orden cerrada y stock actualizado'); return redirect('order',pk=pk)
    s.event(request.user,'consultar_orden',orden_id=pk)
    try: rec=s.recommend(o)
    except Exception: rec=[]; messages.warning(request,'Grafo no disponible')
    return page(request,str(o),order=o,history=Orden.objects.filter(vehiculo=o.vehiculo).order_by('-id'),recommendations=rec,form=form if allowed and not o.cerrada else None)
@login_required
def revisions(request):
    form=RevisionForm(request.POST or None)
    if request.method=='POST' and form.is_valid():
        d=form.cleaned_data; s.mongo.revisiones.insert_one({'orden_id':d['orden'].pk,'autor_id':request.user.pk,'nota':d['nota'],'estado':d['estado']}); return redirect('revisions')
    docs=[dict(id=str(d['_id']),**{k:v for k,v in d.items() if k!='_id'}) for d in s.mongo.revisiones.find({'autor_id':request.user.pk}).sort('_id',-1)]
    return page(request,'Fichas de revisión',form=form,revisions=docs)
@login_required
@require_POST
def revision_action(request,pk,action):
    try: oid=ObjectId(pk)
    except InvalidId: raise Http404
    filt={'_id':oid,'autor_id':request.user.pk}
    if action=='delete': s.mongo.revisiones.delete_one(filt)
    elif action=='update': s.mongo.revisiones.update_one(filt,{'$set':{'estado':'revisado'}})
    else: raise Http404
    return redirect('revisions')
@login_required
def dashboard(request):
    if not request.user.is_superuser: return HttpResponseForbidden('Solo administración')
    metrics=list(s.mongo.actividad.aggregate([{'$group':{'_id':'$accion','total':{'$sum':1}}},{'$sort':{'total':-1}}]))
    metrics=[{'accion':m['_id'],'total':m['total']} for m in metrics]
    consumption=Consumo.objects.values('orden__mecanico__username').annotate(total=Sum('cantidad'))
    hours=Orden.objects.filter(cerrada=True).values('mecanico__username').annotate(total=Sum('horas'))
    return page(request,'Dashboard',metrics=metrics,consumption=consumption,hours=hours,dashboard=True)
