import {defineConfig} from 'vite';
// base './' -> las fuentes se enlazan en relativo a app.css, válido bajo /static/taller/ de Django.
const assetName = info => ((info.names && info.names[0]) || info.name || '').endsWith('.css') ? 'app[extname]' : 'fonts/[name][extname]';
export default defineConfig({base:'./',build:{outDir:'../taller/static/taller',emptyOutDir:true,rollupOptions:{input:'src/main.jsx',output:{entryFileNames:'app.js',assetFileNames:assetName}}}});
