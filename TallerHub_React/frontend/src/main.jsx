import React, {useEffect, useMemo, useRef, useState} from 'react';
import {createRoot} from 'react-dom/client';
import '@fontsource-variable/inter';
import '@fontsource-variable/jetbrains-mono';
import './style.css';

// Django prepara todos los datos en page() y los inyecta con json_script.
const d = JSON.parse(document.getElementById('taller-data').textContent);

/* ---------- Iconos (trazos 24x24) ---------- */
const paths = {
  home: 'M4 10.5 12 4l8 6.5V20a1 1 0 0 1-1 1h-5v-6h-4v6H5a1 1 0 0 1-1-1z',
  plus: 'M12 5v14M5 12h14',
  clipboard: 'M9 4H6a1 1 0 0 0-1 1v15a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V5a1 1 0 0 0-1-1h-3M9 3h6v3H9zM9 12h6M9 16h4',
  chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  settings: 'M12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z',
  logout: 'M15 4h4a1 1 0 0 1 1 1v14a1 1 0 0 1-1 1h-4M10 8l-4 4 4 4M6 12h11',
  box: 'M21 8 12 3 3 8v8l9 5 9-5zM3 8l9 5 9-5M12 13v8',
  car: 'M5 17h14M5 17a2 2 0 1 0 4 0M15 17a2 2 0 1 0 4 0M3 17v-4l2-5h14l2 5v4M3 13h18',
  check: 'M5 12.5 10 17.5 19.5 7',
  alert: 'M12 4 2.5 20h19zM12 10v4M12 17.5v.01',
  search: 'M11 4a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM20 20l-4-4',
  arrow: 'M5 12h14M13 6l6 6-6 6',
  back: 'M19 12H5M11 6l-6 6 6 6',
  lock: 'M6 11h12v9H6zM8.5 11V7.5a3.5 3.5 0 0 1 7 0V11',
  wrench: 'M14.7 6.3a4 4 0 0 0 5 5L21 13l-8 8-3-3 6.3-6.3M14.7 6.3 9 12M14.7 6.3a4 4 0 0 1 5-3.3l-2.7 2.7.6 1.9 1.9.6L22.2 5.5',
  bolt: 'M13 3 5 14h6l-1 7 8-11h-6z',
  graph: 'M6 6a2 2 0 1 0 0 .01M18 6a2 2 0 1 0 0 .01M12 18a2 2 0 1 0 0 .01M7.5 7.5l3.5 8.5M16.5 7.5 13 16M8 6h8',
  db: 'M12 3c4.4 0 8 1.3 8 3s-3.6 3-8 3-8-1.3-8-3 3.6-3 8-3zM4 6v6c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12v6c0 1.7 3.6 3 8 3s8-1.3 8-3v-6',
  note: 'M5 4h10l4 4v12H5zM15 4v4h4M8 13h8M8 17h5',
  trash: 'M4 7h16M9 7V4h6v3M6 7l1 13h10l1-13',
  clock: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3 2',
  eye: 'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12zM12 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6z',
  eyeoff: 'M3 3l18 18M10.6 5.1A10 10 0 0 1 12 5c6.4 0 10 7 10 7a17 17 0 0 1-3.2 4M6.6 6.6A17 17 0 0 0 2 12s3.6 7 10 7a9.8 9.8 0 0 0 5.4-1.6M9.9 9.9a3 3 0 0 0 4.2 4.2',
  command: 'M9 6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3z',
};
function Icon({name, size = 16, className}) {
  return (
    <svg className={className} width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor"
      strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <path d={paths[name] || paths.box}/>
    </svg>
  );
}

/* Icono de estado: anillo a medias = abierta, círculo con check = cerrada. */
function Status({closed, size = 14}) {
  return closed ? (
    <svg className="status done" width={size} height={size} viewBox="0 0 14 14" aria-hidden="true">
      <circle cx="7" cy="7" r="6.5" fill="currentColor"/>
      <path d="M4.2 7.2 6.1 9l3.7-3.8" fill="none" stroke="var(--panel)" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round"/>
    </svg>
  ) : (
    <svg className="status open" width={size} height={size} viewBox="0 0 14 14" aria-hidden="true">
      <circle cx="7" cy="7" r="5.75" fill="none" stroke="currentColor" strokeWidth="1.5"/>
      <path d="M7 3.5a3.5 3.5 0 0 1 0 7z" fill="currentColor"/>
    </svg>
  );
}

/* ---------- Utilidades ---------- */
// "1234ABC · Seat Ibiza" -> ['1234ABC', 'Seat Ibiza']
const splitVehicle = (v = '') => {
  const i = v.indexOf(' · ');
  return i === -1 ? ['', v] : [v.slice(0, i), v.slice(i + 3)];
};
const hue = (s = '') => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) % 360, 7);
// Cada sección tiene su color propio.
const nav = [
  ['home', '/', 'Vista general', 'home', 'orange'],
  ['new', '/orden/nueva/', 'Nueva orden', 'plus', 'orange'],
  ['revisions', '/revisiones/', 'Revisiones', 'clipboard', 'violet'],
  ['dashboard', '/dashboard/', 'Analítica', 'chart', 'blue'],
  ['admin', '/admin/', 'Administración', 'settings', 'yellow'],
];
const toneOf = kind => (nav.find(([k]) => k === kind) || nav[0])[4];
const allowed = ([k]) => (k === 'new' ? d.canCreate : k === 'dashboard' ? d.admin : k === 'admin' ? d.staff : true);
const isMac = typeof navigator !== 'undefined' && /Mac|iPhone|iPad/.test(navigator.platform);

/* ---------- Piezas pequeñas ---------- */
function Csrf() {
  return <input type="hidden" name="csrfmiddlewaretoken" value={d.csrf}/>;
}
function Brand({compact}) {
  return (
    <span className="brand">
      <span className="brandmark"><Icon name="wrench" size={15}/></span>
      {!compact && <span className="brandname">TallerHub</span>}
    </span>
  );
}
function Avatar({name, size = 20}) {
  return (
    <span className="avatar" style={{'--h': hue(name), width: size, height: size, fontSize: size * 0.45}} aria-hidden="true">
      {(name || '?').slice(0, 2).toUpperCase()}
    </span>
  );
}
function Plate({children}) {
  return children ? <span className="plate">{children}</span> : null;
}
function Pill({children, tone = 'neutral'}) {
  return <span className={'pill ' + tone}>{children}</span>;
}
/* Etiqueta de estado con color. */
function Cell({tone, children}) {
  return <span className={'cell ' + tone}>{children}</span>;
}
const OrderCell = ({closed}) => <Cell tone={closed ? 'done' : 'working'}>{closed ? 'Cerrada' : 'Abierta'}</Cell>;
function Kbd({children}) {
  return <kbd className="kbd">{children}</kbd>;
}
function Messages() {
  return d.messages.map((m, i) => (
    <div key={i} className={'notice ' + (m.level || 'info')} role="status">
      <Icon name={m.level === 'success' ? 'check' : 'alert'} size={15}/>
      <span>{m.text}</span>
    </div>
  ));
}
function Empty({icon = 'box', children}) {
  return (
    <div className="empty">
      <span className="empty-icon"><Icon name={icon} size={18}/></span>
      <span>{children}</span>
    </div>
  );
}
function Panel({title, meta, action, children, className = '', tone, icon}) {
  return (
    <section className={'panel ' + className} data-tone={tone}>
      {(title || action) && (
        <div className="panel-head">
          {icon && <span className="key"><Icon name={icon} size={13}/></span>}
          <h2>{title}</h2>
          {meta && <span className="panel-meta">{meta}</span>}
          {action && <div className="panel-action">{action}</div>}
        </div>
      )}
      {children}
    </section>
  );
}
function Segmented({value, onChange, options, label}) {
  return (
    <div className="segmented" role="tablist" aria-label={label}>
      {options.map(([v, t, n]) => (
        <button key={v} type="button" role="tab" aria-selected={value === v} className={value === v ? 'on' : ''} onClick={() => onChange(v)}>
          {t}{n !== undefined && <span className="count">{n}</span>}
        </button>
      ))}
    </div>
  );
}
function Metrics({items}) {
  return (
    <div className="metrics">
      {items.map(m => (
        <div className="metric" data-tone={m.tone} key={m.label}>
          <span className="metric-label"><span className="key"><Icon name={m.icon} size={12}/></span>{m.label}</span>
          <strong className="num">{m.value}</strong>
          <small>{m.detail}</small>
        </div>
      ))}
    </div>
  );
}
function Source({icon = 'db', children}) {
  return <span className="source"><Icon name={icon} size={12}/>{children}</span>;
}

/* ---------- Paleta de comandos (Ctrl/Cmd + K) ----------
   Sin animación de apertura: se usa con teclado muchas veces al día. */
function CommandPalette({open, onClose}) {
  const [q, setQ] = useState('');
  const [i, setI] = useState(0);
  const input = useRef(null);
  const items = useMemo(() => {
    const pages = nav.filter(allowed).map(([k, url, label, icon]) => ({id: 'p' + k, group: 'Ir a', label, icon, url}));
    const orders = [...(d.orders || []), ...(d.history || [])]
      .filter((o, idx, a) => a.findIndex(x => x.id === o.id) === idx)
      .map(o => ({id: 'o' + o.id, group: 'Órdenes', label: o.vehicle, hint: 'OT-' + o.id + ' · ' + o.fault, url: '/orden/' + o.id + '/', closed: o.closed}));
    const all = [...pages, ...orders];
    const t = q.trim().toLowerCase();
    return t ? all.filter(x => (x.label + ' ' + (x.hint || '')).toLowerCase().includes(t)) : all;
  }, [q]);
  useEffect(() => { if (open) { setQ(''); setI(0); } }, [open]);
  useEffect(() => setI(0), [q]);
  if (!open) return null;
  const go = it => { if (it) window.location.href = it.url; };
  const onKey = e => {
    if (e.key === 'ArrowDown') { e.preventDefault(); setI(v => Math.min(v + 1, items.length - 1)); }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setI(v => Math.max(v - 1, 0)); }
    else if (e.key === 'Enter') { e.preventDefault(); go(items[i]); }
    else if (e.key === 'Escape') onClose();
  };
  let lastGroup = null;
  return (
    <div className="cmdk-backdrop" onMouseDown={onClose}>
      <div className="cmdk" role="dialog" aria-modal="true" aria-label="Paleta de comandos" onMouseDown={e => e.stopPropagation()}>
        <div className="cmdk-input">
          <Icon name="search" size={16}/>
          <input ref={input} autoFocus value={q} onChange={e => setQ(e.target.value)} onKeyDown={onKey}
            placeholder="Buscar páginas u órdenes…" aria-label="Buscar" role="combobox" aria-expanded="true"
            aria-controls="cmdk-list" aria-activedescendant={items[i] ? 'cmdk-' + items[i].id : undefined}/>
          <Kbd>Esc</Kbd>
        </div>
        <div className="cmdk-list" id="cmdk-list" role="listbox">
          {items.map((it, idx) => {
            const header = it.group !== lastGroup ? <div className="cmdk-group" key={'g' + it.group}>{it.group}</div> : null;
            lastGroup = it.group;
            return (
              <React.Fragment key={it.id}>
                {header}
                <a id={'cmdk-' + it.id} role="option" aria-selected={idx === i} href={it.url}
                  className={'cmdk-item' + (idx === i ? ' on' : '')} onMouseMove={() => setI(idx)}>
                  {it.icon ? <Icon name={it.icon}/> : <Status closed={it.closed}/>}
                  <span className="cmdk-label">{it.label}</span>
                  {it.hint && <span className="cmdk-hint">{it.hint}</span>}
                  {idx === i && <Icon name="arrow" size={14} className="cmdk-enter"/>}
                </a>
              </React.Fragment>
            );
          })}
          {!items.length && <div className="cmdk-empty">Nada coincide con «{q}».</div>}
        </div>
        <div className="cmdk-foot"><span><Kbd>↑</Kbd><Kbd>↓</Kbd> moverse</span><span><Kbd>↵</Kbd> abrir</span></div>
      </div>
    </div>
  );
}

/* ---------- Acceso (login + OTP) ---------- */
const boardRows = [
  ['OT-214', '4821KLM', 'Pastillas de freno', false],
  ['OT-213', '1234ABC', 'Mantenimiento', true],
  ['OT-212', '7710JHB', 'Fallo de embrague', false],
  ['OT-211', '3390GTR', 'Revisión ITV', true],
];
/* Modo demo: Django manda el código OTP para enseñarlo en pantalla (también sigue en los logs). */
function DemoCode({onUse}) {
  if (!d.demoCode) return null;
  const code = String(d.demoCode);
  return (
    <div className="demo-code" role="note">
      <div className="demo-code-text">
        <span className="demo-code-label"><Icon name="lock" size={12}/>Código de demostración</span>
        <span className="demo-code-value num" aria-label={'Código ' + code.split('').join(' ')}>{code.slice(0, 3)} {code.slice(3)}</span>
      </div>
      <button type="button" className="btn ghost small" onClick={() => onUse(code)}>Usar código</button>
    </div>
  );
}

function Login() {
  const [show, setShow] = useState(false);
  const [code, setCode] = useState('');
  const otp = d.kind === 'otp';
  return (
    <div className="auth">
      <div className="auth-hero">
        <Brand/>
        <div className="hero-copy">
          <span className="eyebrow">Intranet del taller</span>
          <h1>Cada coche,<br/><span>en su sitio.</span></h1>
          <p>Órdenes, piezas y revisiones en un único espacio de trabajo. Sin papeles, sin pizarras.</p>
        </div>
        <div className="board" aria-hidden="true">
          <div className="board-head"><span>Órdenes de hoy</span><span className="num">4</span></div>
          {boardRows.map(([id, plate, job, done], n) => (
            <div className="board-row" style={{'--n': n}} key={id}>
              <span className="num dim">{id}</span><span className="plate">{plate}</span><span className="job">{job}</span><OrderCell closed={done}/>
            </div>
          ))}
          <div className="board-foot"><span className="live"/> Stock sincronizado · Redis</div>
        </div>
        <small className="hero-foot">Proyecto académico · Universidad Loyola</small>
      </div>
      <div className="auth-side">
        <div className="auth-form">
          <div className="mobile-brand"><Brand/></div>
          <span className="auth-symbol"><Icon name={otp ? 'lock' : 'wrench'} size={18}/></span>
          <h1>{otp ? 'Verifica tu acceso' : 'Bienvenido de nuevo'}</h1>
          <p>{otp ? 'Introduce el código de seis dígitos.' : 'Entra con tu usuario del taller.'}</p>
          <Messages/>
          {otp && <DemoCode onUse={setCode}/>}
          <form method="post">
            <Csrf/>
            {otp ? (
              <div className="field">
                <label htmlFor="code">Código de seguridad</label>
                <input id="code" name="code" className="otp num" inputMode="numeric" maxLength={6} pattern="[0-9]{6}"
                  autoComplete="one-time-code" placeholder="000000" required autoFocus
                  value={code} onChange={e => setCode(e.target.value.replace(/\D/g, ''))}/>
                <small className="help"><Icon name="clock" size={12}/> Caduca en 120 s. También aparece en los logs del servicio web.</small>
              </div>
            ) : (
              <>
                <div className="field">
                  <label htmlFor="username">Usuario</label>
                  <input id="username" name="username" placeholder="p. ej. recepcion" autoComplete="username" required autoFocus/>
                </div>
                <div className="field">
                  <label htmlFor="password">Contraseña</label>
                  <div className="password">
                    <input id="password" name="password" type={show ? 'text' : 'password'} autoComplete="current-password" required/>
                    <button type="button" className="icon-btn" onClick={() => setShow(!show)}
                      aria-label={show ? 'Ocultar contraseña' : 'Mostrar contraseña'} aria-pressed={show}>
                      <Icon name={show ? 'eyeoff' : 'eye'} size={15}/>
                    </button>
                  </div>
                </div>
              </>
            )}
            <button className="btn primary wide">{otp ? 'Verificar código' : 'Continuar'}<Icon name="arrow" size={15}/></button>
          </form>
          {otp && <a className="link-quiet" href="/login/"><Icon name="back" size={13}/> Volver al acceso</a>}
          <footer><Icon name="lock" size={12}/> Acceso con doble verificación</footer>
        </div>
      </div>
    </div>
  );
}

/* ---------- Estructura de la app ---------- */
function Shell({children}) {
  const [palette, setPalette] = useState(false);
  useEffect(() => {
    const onKey = e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') { e.preventDefault(); setPalette(p => !p); }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);
  const current = nav.find(([k]) => k === d.kind || (d.kind === 'order' && k === 'home'));
  return (
    <div className="layout" data-tone={toneOf(d.kind)}>
      <aside className="sidebar">
        <div className="workspace">
          <Brand/>
          <span className="ws-env" title="Entorno de demostración"><span className="live"/>Demo</span>
        </div>
        <button type="button" className="search-trigger" onClick={() => setPalette(true)}>
          <Icon name="search" size={14}/><span>Buscar…</span><span className="keys"><Kbd>{isMac ? '⌘' : 'Ctrl'}</Kbd><Kbd>K</Kbd></span>
        </button>
        <nav aria-label="Principal">
          <span className="nav-label">Taller</span>
          {nav.filter(allowed).map(([k, url, label, icon, tone]) => {
            const active = current && current[0] === k;
            return (
              <a key={k} href={url} data-tone={tone} className={active ? 'active' : ''} aria-current={active ? 'page' : undefined}>
                <span className="key"><Icon name={icon} size={13}/></span>{label}
              </a>
            );
          })}
        </nav>
        <div className="sidebar-bottom">
          <div className="me">
            <Avatar name={d.username} size={24}/>
            <span className="me-text"><b>{d.username}</b><small>{d.admin ? 'Administrador' : 'Personal del taller'}</small></span>
            <form method="post" action="/logout/">
              <Csrf/>
              <button className="icon-btn" aria-label="Cerrar sesión" title="Cerrar sesión"><Icon name="logout" size={15}/></button>
            </form>
          </div>
        </div>
      </aside>
      <div className="main">
        <header className="topbar">
          <span className="crumbs">
            <span className="dim">Taller principal</span>
            <span className="sep">/</span>
            <b>{d.kind === 'order' ? 'OT-' + d.order.id : current && current[0] === d.kind ? current[2] : d.title}</b>
          </span>
        </header>
        <main className="content">
          <Messages/>
          {children}
        </main>
      </div>
      <CommandPalette open={palette} onClose={() => setPalette(false)}/>
    </div>
  );
}
function Heading({eyebrow, title, description, children}) {
  return (
    <div className="heading">
      <div>
        {eyebrow && <span className="eyebrow">{eyebrow}</span>}
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {children && <div className="heading-actions">{children}</div>}
    </div>
  );
}

/* ---------- Lista de órdenes ---------- */
function OrderRow({o}) {
  const [plate, model] = splitVehicle(o.vehicle);
  return (
    <a className="row" href={'/orden/' + o.id + '/'}>
      <Status closed={o.closed}/>
      <span className="num dim row-id">OT-{o.id}</span>
      <Plate>{plate}</Plate>
      <span className="row-title">{model}</span>
      <span className="row-sub">{o.fault}</span>
      <span className="row-person"><Avatar name={o.mechanic}/><span>{o.mechanic}</span></span>
      <OrderCell closed={o.closed}/>
      <Icon name="arrow" size={14} className="row-go"/>
    </a>
  );
}
/* Muestra las primeras filas y un botón para ver el resto: con mucho volumen la página no se hace eterna. */
const PAGE = 8;
function Limited({list}) {
  const [all, setAll] = useState(false);
  const shown = all ? list : list.slice(0, PAGE);
  return (
    <>
      {shown.map(o => <OrderRow o={o} key={o.id}/>)}
      {list.length > PAGE && (
        <button type="button" className="more" onClick={() => setAll(!all)} aria-expanded={all}>
          {all ? 'Mostrar menos' : `Ver las ${list.length - PAGE} restantes`}
        </button>
      )}
    </>
  );
}
function OrderList({orders, grouped = true}) {
  if (!orders.length) return <Empty icon="clipboard">No hay órdenes que coincidan.</Empty>;
  if (!grouped) return <div className="rows"><Limited list={orders}/></div>;
  const groups = [['Abiertas', orders.filter(o => !o.closed), false], ['Cerradas', orders.filter(o => o.closed), true]];
  return (
    <div className="rows">
      {groups.filter(([, list]) => list.length).map(([name, list, closed]) => (
        <React.Fragment key={name}>
          <div className={'group ' + (closed ? 'done' : 'working')}><Status closed={closed} size={12}/>{name}<span className="num dim">{list.length}</span></div>
          <Limited list={list}/>
        </React.Fragment>
      ))}
    </div>
  );
}

/* ---------- Vista general ---------- */
function Meter({value, min}) {
  const max = Math.max(min * 3, value, 1);
  const low = value <= min;
  return (
    <span className={'meter' + (low ? ' low' : '')} role="img" aria-label={`${value} unidades, mínimo ${min}`}>
      <span className="meter-fill" style={{width: (value / max) * 100 + '%'}}/>
      <span className="meter-min" style={{left: (min / max) * 100 + '%'}}/>
    </span>
  );
}
function Home() {
  const [filter, setFilter] = useState('all');
  const [stockFilter, setStockFilter] = useState('all');
  const open = d.orders.filter(o => !o.closed).length;
  const orders = d.orders.filter(o => filter === 'all' || (filter === 'closed' ? o.closed : !o.closed));
  const stock = d.stock.filter(p => stockFilter === 'all' || p.stock <= p.minimo);
  const today = new Date().toLocaleDateString('es-ES', {weekday: 'long', day: 'numeric', month: 'long'});
  return (
    <>
      <Heading eyebrow={today} title={'Hola, ' + d.username} description="Así está el taller ahora mismo.">
        {d.canCreate && <a className="btn primary" href="/orden/nueva/"><Icon name="plus" size={15}/>Nueva orden</a>}
      </Heading>
      <Metrics items={[
        {label: 'Abiertas', value: open, icon: 'clipboard', detail: 'Pendientes de cierre', tone: 'working'},
        {label: 'Cerradas', value: d.orders.length - open, icon: 'check', detail: 'Trabajos completados', tone: 'done'},
        {label: 'Referencias', value: d.totalParts, icon: 'box', detail: 'En catálogo', tone: 'teal'},
        {label: 'Stock bajo', value: d.lowParts, icon: 'alert', detail: d.lowParts ? 'Necesitan pedido' : 'Todo cubierto', tone: d.lowParts ? 'stuck' : 'muted'},
      ]}/>
      <Panel tone="orange" icon="clipboard" title="Órdenes de trabajo" meta={<Source>PostgreSQL</Source>} action={
        <Segmented label="Filtrar órdenes" value={filter} onChange={setFilter} options={[
          ['all', 'Todas', d.orders.length], ['open', 'Abiertas', open], ['closed', 'Cerradas', d.orders.length - open]]}/>
      }>
        <OrderList orders={orders} grouped={filter === 'all'}/>
      </Panel>
      <Panel tone="teal" icon="box" title="Inventario" meta={
        <span className={'cache ' + (d.hit ? 'hit' : 'miss')}><span className="live"/>Redis · {d.hit ? 'HIT' : 'MISS'} · <span className="num">{d.ms} ms</span></span>
      } action={
        <Segmented label="Filtrar stock" value={stockFilter} onChange={setStockFilter} options={[['all', 'Todo'], ['low', 'Stock bajo', d.lowParts]]}/>
      }>
        <form method="get" className="search">
          <Icon name="search" size={14}/>
          <input name="q" defaultValue={d.q} placeholder="Buscar pieza…" aria-label="Buscar pieza"/>
          <button className="btn ghost small">Buscar</button>
        </form>
        {stock.length ? (
          <div className="rows">
            {stock.map(p => {
              const low = p.stock <= p.minimo;
              return (
                <div className="row static" key={p.id}>
                  <span className={'part-icon' + (low ? ' low' : '')}><Icon name={low ? 'alert' : 'box'} size={13}/></span>
                  <span className="row-title">{p.nombre}</span>
                  <Meter value={p.stock} min={p.minimo}/>
                  <span className="num qty"><b>{p.stock}</b><span className="dim"> / mín {p.minimo}</span></span>
                  <Cell tone={low ? 'stuck' : 'done'}>{low ? 'Pedir' : 'OK'}</Cell>
                </div>
              );
            })}
          </div>
        ) : <Empty>No se encontraron piezas.</Empty>}
        <div className="panel-foot">Caché de inventario con TTL de 60 s</div>
      </Panel>
    </>
  );
}

/* ---------- Formularios de Django ---------- */
function ServerForm({label = 'Guardar', icon = 'check'}) {
  return (
    <form method="post" className="serverform">
      <Csrf/>
      <div className="fields" dangerouslySetInnerHTML={{__html: d.formHtml}}/>
      <div className="form-actions"><button className="btn primary">{label}<Icon name={icon} size={15}/></button></div>
    </form>
  );
}
function NewOrder() {
  return (
    <>
      <a className="back" href="/"><Icon name="back" size={13}/>Vista general</a>
      <Heading title="Nueva orden de trabajo" description="Elige el vehículo, asigna un mecánico y describe la avería."/>
      <div className="narrow"><Panel tone="orange" icon="wrench" title="Datos de la reparación"><ServerForm label="Crear orden" icon="arrow"/></Panel></div>
    </>
  );
}

/* ---------- Detalle de orden ---------- */
function Prop({label, children}) {
  return <div className="prop"><span className="prop-label">{label}</span><span className="prop-value">{children}</span></div>;
}
function Order() {
  const o = d.order;
  const [plate, model] = splitVehicle(o.vehicle);
  return (
    <>
      <a className="back" href="/"><Icon name="back" size={13}/>Vista general</a>
      <div className="title-block">
        <span className="eyebrow num">OT-{o.id}</span>
        <h1>{model || o.vehicle}</h1>
        <p>{o.fault}</p>
      </div>
      <div className="detail">
        <div className="detail-main">
          <Panel tone="teal" icon="box" title="Consumo de piezas" meta={<Source>PostgreSQL</Source>}>
            {d.consumos.length ? (
              <div className="rows">
                {d.consumos.map((c, i) => (
                  <div className="row static" key={i}>
                    <span className="part-icon"><Icon name="box" size={13}/></span>
                    <span className="row-title">{c.name}</span>
                    <span className="num qty"><b>× {c.qty}</b></span>
                  </div>
                ))}
              </div>
            ) : <Empty>Todavía no hay consumos.</Empty>}
          </Panel>
          {d.formHtml && (
            <Panel tone="green" icon="check" title="Cerrar orden" meta={<span className="dim">Consumo y descuento de stock en una transacción</span>}>
              <ServerForm label="Cerrar y descontar stock"/>
            </Panel>
          )}
          <Panel tone="orange" icon="car" title="Historial del vehículo" meta={<span className="num dim">{d.history.length}</span>}>
            <OrderList orders={d.history} grouped={false}/>
          </Panel>
        </div>
        <aside className="detail-side">
          <div className="props">
            <Prop label="Estado"><OrderCell closed={o.closed}/></Prop>
            <Prop label="Vehículo"><Plate>{plate}</Plate></Prop>
            <Prop label="Mecánico"><Avatar name={o.mechanic}/>{o.mechanic}</Prop>
            <Prop label="Horas"><span className="num">{o.hours} h</span></Prop>
          </div>
          <div className="side-block" data-tone="blue">
            <div className="side-title"><Icon name="graph" size={14}/>Piezas recomendadas<Source>Neo4j</Source></div>
            {d.recommendations.length ? (
              <ul className="recs">
                {d.recommendations.map(r => {
                  const top = Math.max(...d.recommendations.map(x => x.frecuencia));
                  return (
                    <li key={r.id}>
                      <span>{r.nombre}</span>
                      <span className="rec-bar"><span style={{width: (r.frecuencia / top) * 100 + '%'}}/></span>
                      <span className="num dim">{r.frecuencia}</span>
                    </li>
                  );
                })}
              </ul>
            ) : <p className="side-empty">Sin historial para este modelo y avería.</p>}
            <small className="hint">Orientativo; no sustituye el diagnóstico.</small>
          </div>
        </aside>
      </div>
    </>
  );
}

/* ---------- Revisiones ---------- */
function Revisions() {
  const pending = d.revisions.filter(r => r.estado !== 'revisado').length;
  return (
    <>
      <Heading title="Fichas de revisión" description="Notas de seguimiento de cada reparación."/>
      <div className="split">
        <Panel tone="violet" icon="plus" title="Nueva ficha" meta={<Source>MongoDB</Source>}><ServerForm label="Crear ficha" icon="plus"/></Panel>
        <Panel tone="violet" icon="note" title="Mis fichas" meta={<span className="dim"><span className="num">{d.revisions.length}</span> en total · <span className="num">{pending}</span> pendientes</span>}>
          {d.revisions.length ? d.revisions.map(r => {
            const done = r.estado === 'revisado';
            return (
              <article className="revision" key={r.id}>
                <div className="revision-head">
                  <Status closed={done}/>
                  <a className="num" href={'/orden/' + r.orden_id + '/'}>OT-{r.orden_id}</a>
                  <Cell tone={done ? 'done' : 'working'}>{done ? 'Revisado' : 'Pendiente'}</Cell>
                </div>
                <p>{r.nota}</p>
                <div className="actions">
                  {!done && (
                    <form method="post" action={'/revisiones/' + r.id + '/update/'}>
                      <Csrf/><button className="btn ghost small"><Icon name="check" size={13}/>Marcar revisado</button>
                    </form>
                  )}
                  <form method="post" action={'/revisiones/' + r.id + '/delete/'}
                    onSubmit={e => { if (!window.confirm('¿Eliminar esta ficha? No se puede deshacer.')) e.preventDefault(); }}>
                    <Csrf/><button className="btn ghost small danger"><Icon name="trash" size={13}/>Eliminar</button>
                  </form>
                </div>
              </article>
            );
          }) : <Empty icon="note">Aún no tienes fichas.</Empty>}
        </Panel>
      </div>
    </>
  );
}

/* ---------- Analítica ---------- */
function Bars({rows, unit = ''}) {
  if (!rows.length) return <Empty icon="chart">No hay datos registrados.</Empty>;
  const max = Math.max(1, ...rows.map(r => Number(r.value)));
  return (
    <div className="bars">
      {rows.map((r, i) => (
        <div className="bar" key={i}>
          <span className="bar-label">{r.label}</span>
          <span className="bar-track"><span style={{width: (Number(r.value) / max) * 100 + '%'}}/></span>
          <span className="num bar-value">{r.value}{unit}</span>
        </div>
      ))}
    </div>
  );
}
function Dashboard() {
  return (
    <>
      <Heading eyebrow="Analítica" title="Rendimiento del taller" description="Actividad registrada y métricas de reparación."/>
      <Metrics items={[
        {label: 'Eventos', value: d.metrics.reduce((n, m) => n + m.total, 0), icon: 'bolt', detail: 'MongoDB · actividad', tone: 'blue'},
        {label: 'Unidades consumidas', value: d.consumption.reduce((n, m) => n + Number(m.total), 0), icon: 'box', detail: 'PostgreSQL', tone: 'teal'},
        {label: 'Horas registradas', value: d.hours.reduce((n, m) => n + Number(m.total), 0).toFixed(1), icon: 'clock', detail: 'PostgreSQL', tone: 'orange'},
      ]}/>
      <Panel tone="blue" icon="bolt" title="Actividad de la aplicación" meta={<Source>MongoDB · aggregate</Source>}>
        <Bars rows={d.metrics.map(m => ({label: m.accion.replaceAll('_', ' '), value: m.total}))}/>
      </Panel>
      <div className="split">
        <Panel tone="teal" icon="box" title="Consumo por mecánico" meta={<Source>PostgreSQL</Source>}>
          <Bars rows={d.consumption.map(m => ({label: m.orden__mecanico__username, value: m.total}))}/>
        </Panel>
        <Panel tone="orange" icon="clock" title="Horas por mecánico" meta={<Source>PostgreSQL</Source>}>
          <Bars unit=" h" rows={d.hours.map(m => ({label: m.mecanico__username, value: Number(m.total)}))}/>
        </Panel>
      </div>
    </>
  );
}

function App() {
  if (['login', 'otp'].includes(d.kind)) return <Login/>;
  const Component = {home: Home, new: NewOrder, order: Order, revisions: Revisions, dashboard: Dashboard}[d.kind] || Home;
  return <Shell><Component/></Shell>;
}
createRoot(document.getElementById('root')).render(<App/>);
