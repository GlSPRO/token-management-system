       # Приложение: Полный листинг исходного кода
       
       Сформировано: 2026-02-13 03:26:28
       
       Исключено: `.env`, `node_modules`, `__pycache__`, бинарные/медиа файлы и БД-файлы.
       
       
       ---
       
       ## Файл: `config\__init__.py`
       
       ```py
       ```
       
       ---
       
       ## Файл: `config\settings.py`
       
       ```py
       from pathlib import Path       import os       from datetime import timedelta       from dotenv import load_dotenv              BASE_DIR = Path(__file__).resolve().parent.parent       load_dotenv(BASE_DIR / '.env')       
       # SECURITY: override SECRET_KEY in production via env
       SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'change-me-for-production')
       DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'
       ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',') if os.environ.get('DJANGO_ALLOWED_HOSTS') else []
       
       INSTALLED_APPS = [
           'django.contrib.admin',
           'django.contrib.auth',
           'django.contrib.contenttypes',
           'django.contrib.sessions',
           'django.contrib.messages',
           'django.contrib.staticfiles',
           'rest_framework',
           'corsheaders',
           'tokens',
       ]
       
       MIDDLEWARE = [
           'corsheaders.middleware.CorsMiddleware',
           'django.middleware.security.SecurityMiddleware',
           'whitenoise.middleware.WhiteNoiseMiddleware',
           'django.contrib.sessions.middleware.SessionMiddleware',
           'django.middleware.common.CommonMiddleware',
           'django.middleware.csrf.CsrfViewMiddleware',           'django.contrib.auth.middleware.AuthenticationMiddleware',           'tokens.middleware.AuditUserContextMiddleware',           'django.contrib.messages.middleware.MessageMiddleware',           'django.middleware.clickjacking.XFrameOptionsMiddleware',       ]       
       ROOT_URLCONF = 'config.urls'
       
       TEMPLATES = [           {               'BACKEND': 'django.template.backends.django.DjangoTemplates',               'DIRS': [BASE_DIR / 'templates'],               'APP_DIRS': True,               'OPTIONS': {                   'context_processors': [                       'django.template.context_processors.debug',                       'django.template.context_processors.request',
                       'django.contrib.auth.context_processors.auth',
                       'django.contrib.messages.context_processors.messages',
                   ],
               },
           },
       ]
       
       WSGI_APPLICATION = 'config.wsgi.application'
       
       # Database configuration: prefer Postgres via env, fallback to sqlite
       if os.environ.get('DATABASE_HOST'):
           DATABASES = {
               'default': {
                   'ENGINE': 'django.db.backends.postgresql',
                   'NAME': os.environ.get('DATABASE_NAME', 'tokensdb'),
                   'USER': os.environ.get('DATABASE_USER', 'postgres'),
                   'PASSWORD': os.environ.get('DATABASE_PASSWORD', '1'),
                   'HOST': os.environ.get('DATABASE_HOST', 'db'),
                   'PORT': os.environ.get('DATABASE_PORT', '5432'),
               }
           }
       else:
           DATABASES = {
               'default': {
                   'ENGINE': 'django.db.backends.sqlite3',
                   'NAME': BASE_DIR / 'db.sqlite3',
               }
           }
       
       AUTH_PASSWORD_VALIDATORS = []
       
       LANGUAGE_CODE = 'en-us'
       TIME_ZONE = 'UTC'
       USE_I18N = True
       USE_TZ = True
       
       STATIC_URL = '/static/'
       STATIC_ROOT = BASE_DIR / 'staticfiles'
       STATICFILES_DIRS = [
           BASE_DIR / 'frontend',
       ]
       STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
       DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
       
       # REST Framework + Simple JWT configuration
       REST_FRAMEWORK = {           'DEFAULT_AUTHENTICATION_CLASSES': (
               'rest_framework.authentication.SessionAuthentication',
               'rest_framework.authentication.BasicAuthentication',
               'rest_framework_simplejwt.authentication.JWTAuthentication',
           ),
           'DEFAULT_PERMISSION_CLASSES': (
               'rest_framework.permissions.IsAuthenticated',
           ),
           'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',           'PAGE_SIZE': int(os.environ.get('DRF_PAGE_SIZE', 20)),           'EXCEPTION_HANDLER': 'tokens.exceptions.custom_exception_handler',       }       
       # CORS - in dev allow all, override in production
       CORS_ALLOW_ALL_ORIGINS = os.environ.get('CORS_ALLOW_ALL_ORIGINS', 'True') == 'True'
       
       SIMPLE_JWT = {           'ACCESS_TOKEN_LIFETIME': timedelta(minutes=int(os.environ.get('JWT_ACCESS_MINUTES', '60'))),           'REFRESH_TOKEN_LIFETIME': timedelta(days=int(os.environ.get('JWT_REFRESH_DAYS', '1'))),       }              # Public contact address shown on the landing page       CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'support@example.com')              # Email service (SMTP)       # By default uses console backend in dev. To enable real external service,       # set EMAIL_BACKEND to django.core.mail.backends.smtp.EmailBackend       EMAIL_BACKEND = os.environ.get('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')       EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')       EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))       EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True') == 'True'       EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')       EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')       DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER or 'noreply@tockens.local')              # Telegram Bot integration       TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')       TELEGRAM_BOT_USERNAME = os.environ.get('TELEGRAM_BOT_USERNAME', '@GraphBotGleb_bot')       
       ```
       
       ---
       
       ## Файл: `config\urls.py`
       
       ```py
       from django.contrib import admin       from django.urls import path, include       from tokens.views import (           LandingPageView,           TopLabelsView,           InvestorPortalView,           IssuerPortalView,           LabelPortalView,       )              urlpatterns = [           path('', LandingPageView.as_view(), name='landing'),           path('labels/top/', TopLabelsView.as_view(), name='top-labels'),           path('investor/portal/', InvestorPortalView.as_view(), name='investor-portal'),           path('issuer/portal/', IssuerPortalView.as_view(), name='issuer-portal'),           path('label/portal/', LabelPortalView.as_view(), name='label-portal'),           path('admin/', admin.site.urls),           path('api/', include('tokens.urls')),       ]       
       ```
       
       ---
       
       ## Файл: `config\wsgi.py`
       
       ```py
       import os
       from django.core.wsgi import get_wsgi_application
       
       os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
       application = get_wsgi_application()
       
       ```
       
       ---
       
       ## Файл: `docs\openapi.yaml`
       
       ```yaml
       openapi: 3.0.3       info:         title: Tockens API         version: "1.0.0"         description: |           REST API for issuer/label/investor flows.           Includes auth, token lifecycle, orders, dividends, analytics, and import/export.       servers:         - url: /api       paths:         /auth/register/:           post:             summary: Register user by role             requestBody:               required: true               content:                 application/json:                   schema:                     type: object                     required: [username, password, role]                     properties:                       username: { type: string, example: investor01 }                       password: { type: string, example: S3curePass! }                       role: { type: string, enum: [issuer, label, investor] }                       email: { type: string, example: user@example.com }             responses:               "201":                 description: Created               "400":                 $ref: "#/components/responses/BadRequest"         /session/login/:           post:             summary: Session login             requestBody:               required: true               content:                 application/json:                   schema:                     type: object                     required: [username, password]                     properties:                       username: { type: string }                       password: { type: string }             responses:               "200":                 description: Logged in               "400":                 $ref: "#/components/responses/BadRequest"         /session/logout/:           post:             summary: Session logout             responses:               "200":                 description: Logged out         /tokens/:           get:             summary: List tokens             responses:               "200":                 description: OK           post:             summary: Create token             responses:               "201":                 description: Created               "403":                 $ref: "#/components/responses/Forbidden"         /orders/:           get:             summary: List token orders             responses:               "200":                 description: OK           post:             summary: Create token order             requestBody:               required: true               content:                 application/json:                   schema:                     type: object                     properties:                       token_id: { type: integer, example: 10 }                       quantity: { type: number, example: 100 }                       price_per_unit: { type: number, example: 1.25 }                       order_type: { type: string, example: INVESTOR_PURCHASE }             responses:               "201":                 description: Created               "400":                 $ref: "#/components/responses/BadRequest"         /dividend-schedules/:           get:             summary: List dividend schedules             responses:               "200":                 description: OK           post:             summary: Create dividend schedule             responses:               "201":                 description: Created         /dividend-schedules/{id}/execute/:           post:             summary: Execute dividend schedule             parameters:               - in: path                 name: id                 required: true                 schema: { type: integer }             responses:               "200":                 description: Executed               "400":                 $ref: "#/components/responses/BadRequest"         /label/deals/export/:           get:             summary: Export label deals to CSV             responses:               "200":                 description: CSV file                 content:                   text/csv:                     schema:                       type: string                       example: "id,token,investor,quantity,price,created_at"         /label/deals/import/:           post:             summary: Import label deals from CSV             requestBody:               required: true               content:                 multipart/form-data:                   schema:                     type: object                     required: [file]                     properties:                       file:                         type: string                         format: binary             responses:               "200":                 description: Imported                 content:                   application/json:                     schema:                       type: object                       properties:                         imported: { type: integer, example: 12 }                         errors:                           type: array                           items:                             type: object                             properties:                               line: { type: integer, example: 7 }                               error: { type: string, example: "investor not found" }               "400":                 $ref: "#/components/responses/BadRequest"         /openapi.yaml:           get:             summary: OpenAPI specification file             responses:               "200":                 description: YAML file       components:         responses:           BadRequest:             description: Validation error             content:               application/json:                 schema:                   $ref: "#/components/schemas/Error"                 examples:                   invalid_data:                     value:                       code: invalid                       detail: "quantity must be > 0"           Forbidden:             description: Access denied             content:               application/json:                 schema:                   $ref: "#/components/schemas/Error"                 examples:                   forbidden:                     value:                       code: permission_denied                       detail: "role does not have access"         schemas:           Error:             type: object             properties:               code:                 type: string                 example: invalid               detail:                 type: string                 example: "Validation error"       
       ```
       
       ---
       
       ## Файл: `frontend\app\eslint.config.js`
       
       ```js
       import js from '@eslint/js'       import globals from 'globals'       import reactHooks from 'eslint-plugin-react-hooks'       import reactRefresh from 'eslint-plugin-react-refresh'       import tseslint from 'typescript-eslint'       import { defineConfig, globalIgnores } from 'eslint/config'              export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             js.configs.recommended,             tseslint.configs.recommended,             reactHooks.configs.flat.recommended,             reactRefresh.configs.vite,           ],           languageOptions: {             ecmaVersion: 2020,             globals: globals.browser,           },         },       ])       
       ```
       
       ---
       
       ## Файл: `frontend\app\index.html`
       
       ```html
       <!doctype html>       <html lang="en">         <head>           <meta charset="UTF-8" />           <link rel="icon" type="image/svg+xml" href="/vite.svg" />           <meta name="viewport" content="width=device-width, initial-scale=1.0" />           <title>app</title>         </head>         <body>           <div id="root"></div>           <script type="module" src="/src/main.tsx"></script>         </body>       </html>       
       ```
       
       ---
       
       ## Файл: `frontend\app\package.json`
       
       ```json
       {         "name": "app",         "private": true,         "version": "0.0.0",         "type": "module",         "scripts": {           "dev": "vite",           "build": "tsc -b && vite build",           "lint": "eslint .",           "preview": "vite preview"         },         "dependencies": {           "react": "^19.2.0",           "react-dom": "^19.2.0"         },         "devDependencies": {           "@eslint/js": "^9.39.1",           "@types/node": "^24.10.0",           "@types/react": "^19.2.2",           "@types/react-dom": "^19.2.2",           "@vitejs/plugin-react": "^5.1.0",           "autoprefixer": "^10.4.22",           "eslint": "^9.39.1",           "eslint-plugin-react-hooks": "^7.0.1",           "eslint-plugin-react-refresh": "^0.4.24",           "globals": "^16.5.0",           "postcss": "^8.5.6",           "tailwindcss": "^4.1.17",           "typescript": "~5.9.3",           "typescript-eslint": "^8.46.3",           "vite": "^7.2.2"         }       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\README.md`
       
       ```md
       # React + TypeScript + Vite              This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.              Currently, two official plugins are available:              - [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) (or [oxc](https://oxc.rs) when used in [rolldown-vite](https://vite.dev/guide/rolldown)) for Fast Refresh       - [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh              ## React Compiler              The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).              ## Expanding the ESLint configuration              If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:              ```js       export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             // Other configs...                    // Remove tseslint.configs.recommended and replace with this             tseslint.configs.recommendedTypeChecked,             // Alternatively, use this for stricter rules             tseslint.configs.strictTypeChecked,             // Optionally, add this for stylistic rules             tseslint.configs.stylisticTypeChecked,                    // Other configs...           ],           languageOptions: {             parserOptions: {               project: ['./tsconfig.node.json', './tsconfig.app.json'],               tsconfigRootDir: import.meta.dirname,             },             // other options...           },         },       ])       ```              You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:              ```js       // eslint.config.js       import reactX from 'eslint-plugin-react-x'       import reactDom from 'eslint-plugin-react-dom'              export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             // Other configs...             // Enable lint rules for React             reactX.configs['recommended-typescript'],             // Enable lint rules for React DOM             reactDom.configs.recommended,           ],           languageOptions: {             parserOptions: {               project: ['./tsconfig.node.json', './tsconfig.app.json'],               tsconfigRootDir: import.meta.dirname,             },             // other options...           },         },       ])       ```       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\App.css`
       
       ```css
       #root {         max-width: 1280px;         margin: 0 auto;         padding: 2rem;         text-align: center;       }              .logo {         height: 6em;         padding: 1.5em;         will-change: filter;         transition: filter 300ms;       }       .logo:hover {         filter: drop-shadow(0 0 2em #646cffaa);       }       .logo.react:hover {         filter: drop-shadow(0 0 2em #61dafbaa);       }              @keyframes logo-spin {         from {           transform: rotate(0deg);         }         to {           transform: rotate(360deg);         }       }              @media (prefers-reduced-motion: no-preference) {         a:nth-of-type(2) .logo {           animation: logo-spin infinite 20s linear;         }       }              .card {         padding: 2em;       }              .read-the-docs {         color: #888;       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\App.tsx`
       
       ```tsx
       import { useState } from 'react'       import reactLogo from './assets/react.svg'       import viteLogo from '/vite.svg'       import './App.css'              function App() {         const [count, setCount] = useState(0)                return (           <>             <div>               <a href="https://vite.dev" target="_blank">                 <img src={viteLogo} className="logo" alt="Vite logo" />               </a>               <a href="https://react.dev" target="_blank">                 <img src={reactLogo} className="logo react" alt="React logo" />               </a>             </div>             <h1>Vite + React</h1>             <div className="card">               <button onClick={() => setCount((count) => count + 1)}>                 count is {count}               </button>               <p>                 Edit <code>src/App.tsx</code> and save to test HMR               </p>             </div>             <p className="read-the-docs">               Click on the Vite and React logos to learn more             </p>           </>         )       }              export default App       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\index.css`
       
       ```css
       :root {         font-family: system-ui, Avenir, Helvetica, Arial, sans-serif;         line-height: 1.5;         font-weight: 400;                color-scheme: light dark;         color: rgba(255, 255, 255, 0.87);         background-color: #242424;                font-synthesis: none;         text-rendering: optimizeLegibility;         -webkit-font-smoothing: antialiased;         -moz-osx-font-smoothing: grayscale;       }              a {         font-weight: 500;         color: #646cff;         text-decoration: inherit;       }       a:hover {         color: #535bf2;       }              body {         margin: 0;         display: flex;         place-items: center;         min-width: 320px;         min-height: 100vh;       }              h1 {         font-size: 3.2em;         line-height: 1.1;       }              button {         border-radius: 8px;         border: 1px solid transparent;         padding: 0.6em 1.2em;         font-size: 1em;         font-weight: 500;         font-family: inherit;         background-color: #1a1a1a;         cursor: pointer;         transition: border-color 0.25s;       }       button:hover {         border-color: #646cff;       }       button:focus,       button:focus-visible {         outline: 4px auto -webkit-focus-ring-color;       }              @media (prefers-color-scheme: light) {         :root {           color: #213547;           background-color: #ffffff;         }         a:hover {           color: #747bff;         }         button {           background-color: #f9f9f9;         }       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\main.tsx`
       
       ```tsx
       import { StrictMode } from 'react'       import { createRoot } from 'react-dom/client'       import './index.css'       import App from './App.tsx'              createRoot(document.getElementById('root')!).render(         <StrictMode>           <App />         </StrictMode>,       )       
       ```
       
       ---
       
       ## Файл: `frontend\app\tsconfig.app.json`
       
       ```json
       {         "compilerOptions": {           "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.app.tsbuildinfo",           "target": "ES2022",           "useDefineForClassFields": true,           "lib": ["ES2022", "DOM", "DOM.Iterable"],           "module": "ESNext",           "types": ["vite/client"],           "skipLibCheck": true,                  /* Bundler mode */           "moduleResolution": "bundler",           "allowImportingTsExtensions": true,           "verbatimModuleSyntax": true,           "moduleDetection": "force",           "noEmit": true,           "jsx": "react-jsx",                  /* Linting */           "strict": true,           "noUnusedLocals": true,           "noUnusedParameters": true,           "erasableSyntaxOnly": true,           "noFallthroughCasesInSwitch": true,           "noUncheckedSideEffectImports": true         },         "include": ["src"]       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\tsconfig.json`
       
       ```json
       {         "files": [],         "references": [           { "path": "./tsconfig.app.json" },           { "path": "./tsconfig.node.json" }         ]       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\tsconfig.node.json`
       
       ```json
       {         "compilerOptions": {           "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.node.tsbuildinfo",           "target": "ES2023",           "lib": ["ES2023"],           "module": "ESNext",           "types": ["node"],           "skipLibCheck": true,                  /* Bundler mode */           "moduleResolution": "bundler",           "allowImportingTsExtensions": true,           "verbatimModuleSyntax": true,           "moduleDetection": "force",           "noEmit": true,                  /* Linting */           "strict": true,           "noUnusedLocals": true,           "noUnusedParameters": true,           "erasableSyntaxOnly": true,           "noFallthroughCasesInSwitch": true,           "noUncheckedSideEffectImports": true         },         "include": ["vite.config.ts"]       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\vite.config.ts`
       
       ```ts
       import { defineConfig } from 'vite'       import react from '@vitejs/plugin-react'              // https://vite.dev/config/       export default defineConfig({         plugins: [react()],       })       
       ```
       
       ---
       
       ## Файл: `frontend\index.html`
       
       ```html
       <!doctype html>
       <html>
       <head>
         <meta charset="utf-8">
         <meta name="viewport" content="width=device-width, initial-scale=1">
         <title>Token Investment UI (Demo)</title>
         <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css">
         <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.5/font/bootstrap-icons.css">
         <style>
           /* small custom styles to improve spacing and card look */
           body { background: #f8f9fa; }
           .app-navbar { box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
           .token-card { cursor: pointer; transition: transform .12s ease; }
           .token-card:hover { transform: translateY(-4px); }
           .small-muted { font-size: .9rem; color: #6c757d; }
           .panel { min-height: 280px; }
         </style>
       </head>
       <body>
         <div id="root" class="container mt-4"></div>
       
       <!-- React + ReactDOM via CDN for quick demo -->
       <script src="https://unpkg.com/react@17/umd/react.production.min.js"></script>
       <script src="https://unpkg.com/react-dom@17/umd/react-dom.production.min.js"></script>
       <script src="https://unpkg.com/axios/dist/axios.min.js"></script>
       <script>
       const e = React.createElement;
       
         // axios базовый URL - бекенд ожидается на localhost:8000
         axios.defaults.baseURL = 'http://localhost:8000';
       
       function LoginForm({onLogin}){
         const [username, setUsername] = React.useState('');
         const [password, setPassword] = React.useState('');
         const [msg, setMsg] = React.useState('');
       
         function doLogin(){
           setMsg('Выполняется вход...');
           axios.post('/api/auth/token/', {username, password})
             .then(r=>{
               localStorage.setItem('access', r.data.access);
               localStorage.setItem('refresh', r.data.refresh);
               setMsg('Успешно: токен сохранён в localStorage');
               onLogin();
             })
             .catch(e=>{
               setMsg('Ошибка входа: ' + (e.response?.data?.detail || e.message));
             });
         }
       
         return e('div', {className:'card p-3 mb-3'}, [
           e('h5', {className:'mb-3'}, [e('i', {className:'bi bi-person-circle me-2'}), 'Вход']),
           e('div', {className:'mb-2'}, [e('label', {className:'form-label small-muted'}, 'Имя пользователя'), e('input', {className:'form-control', value: username, onChange: (ev)=>setUsername(ev.target.value)})]),
           e('div', {className:'mb-2'}, [e('label', {className:'form-label small-muted'}, 'Пароль'), e('input', {type:'password', className:'form-control', value: password, onChange: (ev)=>setPassword(ev.target.value)})]),
           e('div', {className:'d-flex justify-content-between align-items-center'}, [e('button', {className:'btn btn-success', onClick: doLogin}, [e('i', {className:'bi bi-box-arrow-in-right me-1'}), 'Войти']), e('div', {className:'text-muted small'}, msg)]),
         ]);
       }
       
       function TokenList({onSelect}){
         const [tokens, setTokens] = React.useState([]);
         const [loading, setLoading] = React.useState(false);
         const [msg, setMsg] = React.useState('');
       
         function load(){
           setLoading(true); setMsg('Загрузка...');
           axios.get('/api/tokens/')
             .then(r=>{ setTokens(r.data.results || r.data); setMsg(''); })
             .catch(e=> setMsg('Ошибка при загрузке: ' + (e.response?.data?.detail || e.message)))
             .finally(()=>setLoading(false));
         }
       
         React.useEffect(()=>{ load(); }, []);
       
         return e('div', {className:'card p-3 mb-3 panel'}, [
           e('h5', {className:'mb-3'}, 'Список токенов'),
           loading ? e('div', {className:'text-center py-4'}, e('div', {className:'spinner-border text-primary', role:'status'}, e('span', {className:'visually-hidden'}, 'Загрузка')))
             : e('div', {className:'row g-2'}, tokens.map(t=>
               e('div', {key: t.id, className:'col-12'}, e('div', {className:'d-flex align-items-center token-card p-2 bg-white shadow-sm rounded'}, [
                 e('div', {className:'flex-grow-1'}, [e('div', {className:'h6 mb-0'}, t.name || ('Токен ' + t.id)), e('div', {className:'small-muted'}, 'Цена: ' + (t.price || t.current_price || '—'))]),
                 e('div', {}, [e('button', {className:'btn btn-sm btn-outline-primary', onClick: ()=>onSelect(t.id)}, [e('i', {className:'bi bi-eye me-1'}), 'Открыть'])])
               ]))) ),
         e('div', {className:'mt-3 d-flex justify-content-between align-items-center'}, [e('div', {className:'text-danger small'}, msg), e('button', {className:'btn btn-outline-secondary btn-sm', onClick: load}, [e('i', {className:'bi bi-arrow-clockwise me-1'}), 'Обновить'])])
         ]);
       }
       
       function TokenDetails({tokenId}){
         const [token, setToken] = React.useState(null);
         const [price, setPrice] = React.useState('');
         const [msg, setMsg] = React.useState('');
       
         React.useEffect(()=>{
           if (!tokenId) return;
           setMsg('Загрузка...');
           axios.get('/api/tokens/' + tokenId + '/')
             .then(r=>{ setToken(r.data); setPrice(r.data.current_price || ''); setMsg(''); })
             .catch(e=> setMsg('Ошибка: ' + (e.response?.data?.detail || e.message)));
         }, [tokenId]);
       
         function updatePrice(){
           const access = localStorage.getItem('access') || '';
           if (!access) { setMsg('Требуется войти (JWT в localStorage под ключом "access")'); return }
           axios.post('/api/tokens/' + tokenId + '/update_price/', {price}, {headers: {Authorization: 'Bearer ' + access}})
             .then(r=>{ setMsg('Цена обновлена'); setToken(prev=> ({...prev, current_price: price})); })
             .catch(e=> setMsg('Ошибка: ' + (e.response?.data?.detail || e.message)));
         }
       
         if (!tokenId) return e('div', {className:'card p-3'}, 'Выберите токен');
       
         return e('div', {className:'card p-3'}, [
           e('h5', {}, token ? (token.name || ('Токен ' + token.id)) : 'Сведения'),
           token ? e('div', {}, [
             e('p', {}, 'Текущая цена: ' + (token.current_price || '—')),
             e('p', {}, 'Эмитент: ' + (token.issuer_name || token.issuer || '—')),
           ]) : null,
           e('div', {className:'form-group'}, [e('label', {}, 'Новая цена'), e('input', {className:'form-control', value: price, onChange: ev=>setPrice(ev.target.value)})]),
           e('div', {className:'d-flex gap-2'}, [e('button', {className:'btn btn-primary', onClick: updatePrice}, 'Обновить цену')]),
           e('div', {className:'mt-2 text-info'}, msg)
         ]);
       }
       
       function App(){
         const [selected, setSelected] = React.useState(null);
         const [loggedIn, setLoggedIn] = React.useState(!!localStorage.getItem('access'));
       
         function handleLogout(){ localStorage.removeItem('access'); localStorage.removeItem('refresh'); setLoggedIn(false); }
       
         return e('div', {className:''}, [
           // Navbar
           e('nav', {className:'navbar navbar-expand-lg navbar-light bg-white app-navbar mb-4'}, e('div', {className:'container-fluid'}, [
             e('a', {className:'navbar-brand fw-bold', href:'#'}, [e('i', {className:'bi bi-coin me-2 text-warning'}), 'Tockens UI']),
             e('div', {className:'d-flex align-items-center'}, [
               loggedIn ? e('div', {className:'me-2'}, e('button', {className:'btn btn-outline-danger btn-sm', onClick: handleLogout}, [e('i', {className:'bi bi-box-arrow-right me-1'}), 'Выйти'])) : null
             ])
           ])),
       
           e('div', {className:'container'}, [
             e('div', {className:'row'}, [
               e('div', {className:'col-lg-4 mb-3'}, !loggedIn ? e(LoginForm, {onLogin: ()=>setLoggedIn(true)}) : e(TokenList, {onSelect: id=>setSelected(id)})),
               e('div', {className:'col-lg-8'}, e(TokenDetails, {tokenId: selected}))
             ])
           ])
         ]);
       }
       
       ReactDOM.render(e(App), document.getElementById('root'));
       </script>
       </body>
       </html>
       ```
       
       ---
       
       ## Файл: `manage.py`
       
       ```py
       #!/usr/bin/env python
       import os
       import sys
       
       if __name__ == '__main__':
           os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
           try:
               from django.core.management import execute_from_command_line
           except ImportError as exc:
               raise ImportError(
                   "Couldn't import Django. Are you sure it's installed and available on your PYTHONPATH environment variable?"
               ) from exc
           execute_from_command_line(sys.argv)
       
       ```
       
       ---
       
       ## Файл: `README.md`
       
       ```md
       # Django Token Investment              Полноценное учебное приложение для демонстрации защищённой клиент‑серверной системы инвестиций в токены. Проект включает элементы серверной логики (ORM + хранимые процедуры), аудит, бэкапы, API, клиентский прототип и тесты.
              ## Состав предметной области       Основные сущности (все представлены в `tokens/models.py`):
       - **Issuer / Label / Investor / Token / Holding / Transaction / PriceHistory** — базовый цикл эмиссии и продаж.       - **UserProfile** — связывает Django‑пользователя с ролью и доменным объектом.
       - **UserPreference** — серверное хранилище тем, форматов дат/чисел, размера страниц, горячих клавиш и сохранённых фильтров.
       - **TokenOrder** — заявки лейблов и инвесторов (покупка/продажа); служат входом для процедур и аналитики.
       - **DividendSchedule / DividendPayout** — расписание начислений и фактические выплаты процентов инвесторам.
       - **AnalyticsSnapshot** — материал для отчётов и визуализаций (агрегаты по токенам).
              Отчётные представления (`sql/business_operations.sql`):       - `token_performance_view` — текущие остатки лейблов/инвесторов и рыночная стоимость портфеля.
       - `investor_dividend_view` — свод по выплаченным дивидендам.
              ## Быстрый старт (PowerShell, SQLite по умолчанию)
       ```powershell       python -m venv .venv       .\.venv\Scripts\Activate.ps1       pip install -r requirements.txt       python manage.py migrate       python manage.py createsuperuser       python manage.py runserver       ```       UI‑демо: получив JWT (`POST /api/auth/token/`), сохраните `access` в `localStorage` и откройте `frontend/index.html` (например, `python -m http.server 3000` из каталога `frontend`).
              ## Postgres и миграции
       Хранимые процедуры/VIEW применяются только при работе с PostgreSQL (используются из API и management-команд). Настройка окружения через переменные:
       ```powershell
       $env:DATABASE_HOST = 'localhost'
       $env:DATABASE_NAME = 'tokensdb'
       $env:DATABASE_USER = 'postgres'       $env:DATABASE_PASSWORD = 'postgres'       python manage.py migrate --noinput       ```       Используемые процедуры (см. `sql/business_operations.sql`):       1. `sp_issue_tokens` — атомарное размещение токенов эмитента лейблу.       2. `sp_label_sell_tokens` — продажа лейблом инвестору с обновлением остатков и журнала.
       3. `sp_run_dividend_schedule` — начисление процентов всем инвесторам по расписанию.
              При работе через ORM код автоматически переключается на эти процедуры, если `connection.vendor == 'postgresql'`. Управляемый запуск расписаний доступен:
       ```powershell       python manage.py run_dividend_schedule <schedule_id>       ```       и по API `POST /api/dividend-schedules/{id}/execute/` (для роли Issuer).              ## API
       Базовое пространство `/api/` (см. `tokens/urls.py`). Дополнительно к CRUD по основным моделям доступны:
       - `/api/user-preferences/` — сохранение настроек интерфейса (горячие клавиши, тема, фильтры).
       - `/api/orders/` — заявки лейблов/инвесторов.
       - `/api/dividend-schedules/` (+ `/execute/`) и `/api/dividend-payouts/`.       - `/api/analytics-snapshots/` — готовые к выгрузке срезы для отчётов.
              JWT: `POST /api/auth/token/`, `POST /api/auth/token/refresh/`. Профиль — `GET /api/auth/me/`. Дашборды по ролям находятся в `/api/dashboard/*`.
              ## Тестирование       Команда `python manage.py test` покрывает базовые e2e‑сценарии (эмиссия → продажа → портфель), работу настроек/ордеров и выполнение дивидендов. Расширяйте `tokens/tests.py` под собственные кейсы.
              ## Бэкапы и восстановление       PowerShell‑скрипты в `scripts/`:
       - `scripts/backup.ps1` — создание дампа БД (для Postgres — `pg_dump`, для SQLite — копия файла).
       - `scripts/restore.ps1` — восстановление из дампа.
       Регламент: описывайте частоту и места хранения дампов в README_LOCAL или пояснительной записке, демонстрируйте восстановление на стенде.
              ## Документация       - `README_LOCAL.md` — зачистка под локальный запуск и регламенты (Postgres/Docker, секреты, backup/restore).
       - Пояснительная записка (структура из задания) должна ссылаться на: ER‑диаграмму, словарь данных, меры защиты (RBAC, аудит, шифрование), план тестирования, регламент резервных копий.
              ## Полезные команды       ```powershell
       # загрузка демонстрационных данных       python manage.py seed_demo              # бэкап / восстановление       .\scripts\backup.ps1       .\scripts\restore.ps1
              # запуск начисления дивидендов через ORM/процедуру
       python manage.py run_dividend_schedule 1       ```              Следите за обновлением переменных окружения (`.env`, `.env.example`), параметров JWT/CORS и зафиксируйте изменения в Git с понятной историей (требование курсового проекта).
       ```
       
       ---
       
       ## Файл: `README_LOCAL.md`
       
       ```md
       # Локальный запуск и эксплуатация              ## 1. Базовая настройка окружения       ```powershell       python -m venv .venv       .\.venv\Scripts\Activate.ps1       pip install -r requirements.txt       ```       Скрипт `.\scripts\run_local.ps1` автоматизирует создание виртуального окружения, установку зависимостей и запуск `python manage.py runserver` на `http://127.0.0.1:8000`.
              ## 2. Переменные окружения       Основной файл `.env` создаётся из `.env.example`. Минимальный набор для PostgreSQL:
       ```properties
       DATABASE_HOST=localhost       DATABASE_NAME=tokensdb       DATABASE_USER=postgres       DATABASE_PASSWORD=postgres       ```       *SQLite используется автоматически, если переменные не заданы.*
              ## 3. Миграции и хранимые процедуры       ```powershell
       python manage.py migrate
       ```       Команда применяет все ORM‑миграции и, при подключении к PostgreSQL, разворачивает SQL из `tokens/migrations/0004_business_sql.py`, в том числе `sp_issue_tokens`, `sp_label_sell_tokens`, `sp_run_dividend_schedule` и VIEW `token_performance_view`, `investor_dividend_view`.
              Проверка на стенде: выполните `python manage.py run_dividend_schedule <id>` и убедитесь, что в `tokens_dividendpayout` появились записи.
              ## 4. Доступы и роли       - Superuser создаётся через `python manage.py createsuperuser`.
       - Остальные пользователи регистрируются через `/api/auth/register/` с ролью `issuer|label|investor`. Права в API контролируются `tokens/permissions.py`.
              ## 5. Бэкапы/restore
       Скрипты PowerShell:
       - `.\scripts\backup.ps1` — формирует дамп (для SQLite копия `db.sqlite3`, для PostgreSQL использует `pg_dump` с параметрами из `.env`).
       - `.\scripts\restore.ps1` — разворачивает дамп, затем автоматически запускает `python manage.py migrate` и `python manage.py runserver` (при необходимости можно закомментировать).
              Рекомендуемый регламент: ежедневные инкрементальные бэкапы + еженедельный полный; хранение на отдельном диске/облаке; ежемесячная проверка восстановления на тестовом сервере.              ## 6. Полезные команды       ```powershell
       # загрузка демо-данных       python manage.py seed_demo              # выполнение дивидендного расписания       python manage.py run_dividend_schedule 1
              # экспорт/импорт можно дополнять своими скриптами в каталоге scripts/
       ```              ## 7. Клиент и отчёты       - Демо UI: `frontend/index.html` (локальный сервер `python -m http.server 3000`).
       - Отчётные данные доступны через `/api/analytics-snapshots/`, `token_performance_view`, `investor_dividend_view` (подключайтесь напрямую из BI‑инструментов или экспортируйте CSV через API).
              ## 8. Пояснительная записка       При подготовке курсового материала зафиксируйте:       - ER‑диаграмму из `Диаграмма без названия.drawio.pdf`,
       - описание процедур/триггеров, мер защиты, backup/restore,
       - тест-план и журналы прогонов (`python manage.py test`, отчёты по SQL-инъекциям и т.п.).
              История Git должна отражать ключевые этапы (анализ, проектирование, реализация, тестирование, документирование).
       
       ```
       
       ---
       
       ## Файл: `reports\full_code_appendix.md`
       
       ```md
       # Приложение: Полный листинг исходного кода
       
       Сформировано: 2026-02-13 03:26:28
       
       Исключено: `.env`, `node_modules`, `__pycache__`, бинарные/медиа файлы и БД-файлы.
       
       
       ---
       
       ## Файл: `config\__init__.py`
       
       ```py
       ```
       
       ---
       
       ## Файл: `config\settings.py`
       
       ```py
       from pathlib import Path       import os       from datetime import timedelta       from dotenv import load_dotenv              BASE_DIR = Path(__file__).resolve().parent.parent       load_dotenv(BASE_DIR / '.env')       
       # SECURITY: override SECRET_KEY in production via env
       SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'change-me-for-production')
       DEBUG = os.environ.get('DJANGO_DEBUG', 'True') == 'True'
       ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', '').split(',') if os.environ.get('DJANGO_ALLOWED_HOSTS') else []
       
       INSTALLED_APPS = [
           'django.contrib.admin',
           'django.contrib.auth',
           'django.contrib.contenttypes',
           'django.contrib.sessions',
           'django.contrib.messages',
           'django.contrib.staticfiles',
           'rest_framework',
           'corsheaders',
           'tokens',
       ]
       
       MIDDLEWARE = [
           'corsheaders.middleware.CorsMiddleware',
           'django.middleware.security.SecurityMiddleware',
           'whitenoise.middleware.WhiteNoiseMiddleware',
           'django.contrib.sessions.middleware.SessionMiddleware',
           'django.middleware.common.CommonMiddleware',
           'django.middleware.csrf.CsrfViewMiddleware',           'django.contrib.auth.middleware.AuthenticationMiddleware',           'tokens.middleware.AuditUserContextMiddleware',           'django.contrib.messages.middleware.MessageMiddleware',           'django.middleware.clickjacking.XFrameOptionsMiddleware',       ]       
       ROOT_URLCONF = 'config.urls'
       
       TEMPLATES = [           {               'BACKEND': 'django.template.backends.django.DjangoTemplates',               'DIRS': [BASE_DIR / 'templates'],               'APP_DIRS': True,               'OPTIONS': {                   'context_processors': [                       'django.template.context_processors.debug',                       'django.template.context_processors.request',
                       'django.contrib.auth.context_processors.auth',
                       'django.contrib.messages.context_processors.messages',
                   ],
               },
           },
       ]
       
       WSGI_APPLICATION = 'config.wsgi.application'
       
       # Database configuration: prefer Postgres via env, fallback to sqlite
       if os.environ.get('DATABASE_HOST'):
           DATABASES = {
               'default': {
                   'ENGINE': 'django.db.backends.postgresql',
                   'NAME': os.environ.get('DATABASE_NAME', 'tokensdb'),
                   'USER': os.environ.get('DATABASE_USER', 'postgres'),
                   'PASSWORD': os.environ.get('DATABASE_PASSWORD', '1'),
                   'HOST': os.environ.get('DATABASE_HOST', 'db'),
                   'PORT': os.environ.get('DATABASE_PORT', '5432'),
               }
           }
       else:
           DATABASES = {
               'default': {
                   'ENGINE': 'django.db.backends.sqlite3',
                   'NAME': BASE_DIR / 'db.sqlite3',
               }
           }
       
       AUTH_PASSWORD_VALIDATORS = []
       
       LANGUAGE_CODE = 'en-us'
       TIME_ZONE = 'UTC'
       USE_I18N = True
       USE_TZ = True
       
       STATIC_URL = '/static/'
       STATIC_ROOT = BASE_DIR / 'staticfiles'
       STATICFILES_DIRS = [
           BASE_DIR / 'frontend',
       ]
       STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
       DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
       
       # REST Framework + Simple JWT configuration
       REST_FRAMEWORK = {           'DEFAULT_AUTHENTICATION_CLASSES': (
               'rest_framework.authentication.SessionAuthentication',
               'rest_framework.authentication.BasicAuthentication',
               'rest_framework_simplejwt.authentication.JWTAuthentication',
           ),
           'DEFAULT_PERMISSION_CLASSES': (
               'rest_framework.permissions.IsAuthenticated',
           ),
           'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',           'PAGE_SIZE': int(os.environ.get('DRF_PAGE_SIZE', 20)),           'EXCEPTION_HANDLER': 'tokens.exceptions.custom_exception_handler',       }       
       # CORS - in dev allow all, override in production
       CORS_ALLOW_ALL_ORIGINS = os.environ.get('CORS_ALLOW_ALL_ORIGINS', 'True') == 'True'
       
       SIMPLE_JWT = {           'ACCESS_TOKEN_LIFETIME': timedelta(minutes=int(os.environ.get('JWT_ACCESS_MINUTES', '60'))),           'REFRESH_TOKEN_LIFETIME': timedelta(days=int(os.environ.get('JWT_REFRESH_DAYS', '1'))),       }              # Public contact address shown on the landing page       CONTACT_EMAIL = os.environ.get('CONTACT_EMAIL', 'support@example.com')              # Email service (SMTP)       # By default uses console backend in dev. To enable real external service,       # set EMAIL_BACKEND to django.core.mail.backends.smtp.EmailBackend       EMAIL_BACKEND = os.environ.get('EMAIL_BACKEND', 'django.core.mail.backends.console.EmailBackend')       EMAIL_HOST = os.environ.get('EMAIL_HOST', 'smtp.gmail.com')       EMAIL_PORT = int(os.environ.get('EMAIL_PORT', '587'))       EMAIL_USE_TLS = os.environ.get('EMAIL_USE_TLS', 'True') == 'True'       EMAIL_HOST_USER = os.environ.get('EMAIL_HOST_USER', '')       EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_HOST_PASSWORD', '')       DEFAULT_FROM_EMAIL = os.environ.get('DEFAULT_FROM_EMAIL', EMAIL_HOST_USER or 'noreply@tockens.local')              # Telegram Bot integration       TELEGRAM_BOT_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')       TELEGRAM_BOT_USERNAME = os.environ.get('TELEGRAM_BOT_USERNAME', '@GraphBotGleb_bot')       
       ```
       
       ---
       
       ## Файл: `config\urls.py`
       
       ```py
       from django.contrib import admin       from django.urls import path, include       from tokens.views import (           LandingPageView,           TopLabelsView,           InvestorPortalView,           IssuerPortalView,           LabelPortalView,       )              urlpatterns = [           path('', LandingPageView.as_view(), name='landing'),           path('labels/top/', TopLabelsView.as_view(), name='top-labels'),           path('investor/portal/', InvestorPortalView.as_view(), name='investor-portal'),           path('issuer/portal/', IssuerPortalView.as_view(), name='issuer-portal'),           path('label/portal/', LabelPortalView.as_view(), name='label-portal'),           path('admin/', admin.site.urls),           path('api/', include('tokens.urls')),       ]       
       ```
       
       ---
       
       ## Файл: `config\wsgi.py`
       
       ```py
       import os
       from django.core.wsgi import get_wsgi_application
       
       os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
       application = get_wsgi_application()
       
       ```
       
       ---
       
       ## Файл: `docs\openapi.yaml`
       
       ```yaml
       openapi: 3.0.3       info:         title: Tockens API         version: "1.0.0"         description: |           REST API for issuer/label/investor flows.           Includes auth, token lifecycle, orders, dividends, analytics, and import/export.       servers:         - url: /api       paths:         /auth/register/:           post:             summary: Register user by role             requestBody:               required: true               content:                 application/json:                   schema:                     type: object                     required: [username, password, role]                     properties:                       username: { type: string, example: investor01 }                       password: { type: string, example: S3curePass! }                       role: { type: string, enum: [issuer, label, investor] }                       email: { type: string, example: user@example.com }             responses:               "201":                 description: Created               "400":                 $ref: "#/components/responses/BadRequest"         /session/login/:           post:             summary: Session login             requestBody:               required: true               content:                 application/json:                   schema:                     type: object                     required: [username, password]                     properties:                       username: { type: string }                       password: { type: string }             responses:               "200":                 description: Logged in               "400":                 $ref: "#/components/responses/BadRequest"         /session/logout/:           post:             summary: Session logout             responses:               "200":                 description: Logged out         /tokens/:           get:             summary: List tokens             responses:               "200":                 description: OK           post:             summary: Create token             responses:               "201":                 description: Created               "403":                 $ref: "#/components/responses/Forbidden"         /orders/:           get:             summary: List token orders             responses:               "200":                 description: OK           post:             summary: Create token order             requestBody:               required: true               content:                 application/json:                   schema:                     type: object                     properties:                       token_id: { type: integer, example: 10 }                       quantity: { type: number, example: 100 }                       price_per_unit: { type: number, example: 1.25 }                       order_type: { type: string, example: INVESTOR_PURCHASE }             responses:               "201":                 description: Created               "400":                 $ref: "#/components/responses/BadRequest"         /dividend-schedules/:           get:             summary: List dividend schedules             responses:               "200":                 description: OK           post:             summary: Create dividend schedule             responses:               "201":                 description: Created         /dividend-schedules/{id}/execute/:           post:             summary: Execute dividend schedule             parameters:               - in: path                 name: id                 required: true                 schema: { type: integer }             responses:               "200":                 description: Executed               "400":                 $ref: "#/components/responses/BadRequest"         /label/deals/export/:           get:             summary: Export label deals to CSV             responses:               "200":                 description: CSV file                 content:                   text/csv:                     schema:                       type: string                       example: "id,token,investor,quantity,price,created_at"         /label/deals/import/:           post:             summary: Import label deals from CSV             requestBody:               required: true               content:                 multipart/form-data:                   schema:                     type: object                     required: [file]                     properties:                       file:                         type: string                         format: binary             responses:               "200":                 description: Imported                 content:                   application/json:                     schema:                       type: object                       properties:                         imported: { type: integer, example: 12 }                         errors:                           type: array                           items:                             type: object                             properties:                               line: { type: integer, example: 7 }                               error: { type: string, example: "investor not found" }               "400":                 $ref: "#/components/responses/BadRequest"         /openapi.yaml:           get:             summary: OpenAPI specification file             responses:               "200":                 description: YAML file       components:         responses:           BadRequest:             description: Validation error             content:               application/json:                 schema:                   $ref: "#/components/schemas/Error"                 examples:                   invalid_data:                     value:                       code: invalid                       detail: "quantity must be > 0"           Forbidden:             description: Access denied             content:               application/json:                 schema:                   $ref: "#/components/schemas/Error"                 examples:                   forbidden:                     value:                       code: permission_denied                       detail: "role does not have access"         schemas:           Error:             type: object             properties:               code:                 type: string                 example: invalid               detail:                 type: string                 example: "Validation error"       
       ```
       
       ---
       
       ## Файл: `frontend\app\eslint.config.js`
       
       ```js
       import js from '@eslint/js'       import globals from 'globals'       import reactHooks from 'eslint-plugin-react-hooks'       import reactRefresh from 'eslint-plugin-react-refresh'       import tseslint from 'typescript-eslint'       import { defineConfig, globalIgnores } from 'eslint/config'              export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             js.configs.recommended,             tseslint.configs.recommended,             reactHooks.configs.flat.recommended,             reactRefresh.configs.vite,           ],           languageOptions: {             ecmaVersion: 2020,             globals: globals.browser,           },         },       ])       
       ```
       
       ---
       
       ## Файл: `frontend\app\index.html`
       
       ```html
       <!doctype html>       <html lang="en">         <head>           <meta charset="UTF-8" />           <link rel="icon" type="image/svg+xml" href="/vite.svg" />           <meta name="viewport" content="width=device-width, initial-scale=1.0" />           <title>app</title>         </head>         <body>           <div id="root"></div>           <script type="module" src="/src/main.tsx"></script>         </body>       </html>       
       ```
       
       ---
       
       ## Файл: `frontend\app\package.json`
       
       ```json
       {         "name": "app",         "private": true,         "version": "0.0.0",         "type": "module",         "scripts": {           "dev": "vite",           "build": "tsc -b && vite build",           "lint": "eslint .",           "preview": "vite preview"         },         "dependencies": {           "react": "^19.2.0",           "react-dom": "^19.2.0"         },         "devDependencies": {           "@eslint/js": "^9.39.1",           "@types/node": "^24.10.0",           "@types/react": "^19.2.2",           "@types/react-dom": "^19.2.2",           "@vitejs/plugin-react": "^5.1.0",           "autoprefixer": "^10.4.22",           "eslint": "^9.39.1",           "eslint-plugin-react-hooks": "^7.0.1",           "eslint-plugin-react-refresh": "^0.4.24",           "globals": "^16.5.0",           "postcss": "^8.5.6",           "tailwindcss": "^4.1.17",           "typescript": "~5.9.3",           "typescript-eslint": "^8.46.3",           "vite": "^7.2.2"         }       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\README.md`
       
       ```md
       # React + TypeScript + Vite              This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.              Currently, two official plugins are available:              - [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) (or [oxc](https://oxc.rs) when used in [rolldown-vite](https://vite.dev/guide/rolldown)) for Fast Refresh       - [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh              ## React Compiler              The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).              ## Expanding the ESLint configuration              If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:              ```js       export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             // Other configs...                    // Remove tseslint.configs.recommended and replace with this             tseslint.configs.recommendedTypeChecked,             // Alternatively, use this for stricter rules             tseslint.configs.strictTypeChecked,             // Optionally, add this for stylistic rules             tseslint.configs.stylisticTypeChecked,                    // Other configs...           ],           languageOptions: {             parserOptions: {               project: ['./tsconfig.node.json', './tsconfig.app.json'],               tsconfigRootDir: import.meta.dirname,             },             // other options...           },         },       ])       ```              You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:              ```js       // eslint.config.js       import reactX from 'eslint-plugin-react-x'       import reactDom from 'eslint-plugin-react-dom'              export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             // Other configs...             // Enable lint rules for React             reactX.configs['recommended-typescript'],             // Enable lint rules for React DOM             reactDom.configs.recommended,           ],           languageOptions: {             parserOptions: {               project: ['./tsconfig.node.json', './tsconfig.app.json'],               tsconfigRootDir: import.meta.dirname,             },             // other options...           },         },       ])       ```       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\App.css`
       
       ```css
       #root {         max-width: 1280px;         margin: 0 auto;         padding: 2rem;         text-align: center;       }              .logo {         height: 6em;         padding: 1.5em;         will-change: filter;         transition: filter 300ms;       }       .logo:hover {         filter: drop-shadow(0 0 2em #646cffaa);       }       .logo.react:hover {         filter: drop-shadow(0 0 2em #61dafbaa);       }              @keyframes logo-spin {         from {           transform: rotate(0deg);         }         to {           transform: rotate(360deg);         }       }              @media (prefers-reduced-motion: no-preference) {         a:nth-of-type(2) .logo {           animation: logo-spin infinite 20s linear;         }       }              .card {         padding: 2em;       }              .read-the-docs {         color: #888;       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\App.tsx`
       
       ```tsx
       import { useState } from 'react'       import reactLogo from './assets/react.svg'       import viteLogo from '/vite.svg'       import './App.css'              function App() {         const [count, setCount] = useState(0)                return (           <>             <div>               <a href="https://vite.dev" target="_blank">                 <img src={viteLogo} className="logo" alt="Vite logo" />               </a>               <a href="https://react.dev" target="_blank">                 <img src={reactLogo} className="logo react" alt="React logo" />               </a>             </div>             <h1>Vite + React</h1>             <div className="card">               <button onClick={() => setCount((count) => count + 1)}>                 count is {count}               </button>               <p>                 Edit <code>src/App.tsx</code> and save to test HMR               </p>             </div>             <p className="read-the-docs">               Click on the Vite and React logos to learn more             </p>           </>         )       }              export default App       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\index.css`
       
       ```css
       :root {         font-family: system-ui, Avenir, Helvetica, Arial, sans-serif;         line-height: 1.5;         font-weight: 400;                color-scheme: light dark;         color: rgba(255, 255, 255, 0.87);         background-color: #242424;                font-synthesis: none;         text-rendering: optimizeLegibility;         -webkit-font-smoothing: antialiased;         -moz-osx-font-smoothing: grayscale;       }              a {         font-weight: 500;         color: #646cff;         text-decoration: inherit;       }       a:hover {         color: #535bf2;       }              body {         margin: 0;         display: flex;         place-items: center;         min-width: 320px;         min-height: 100vh;       }              h1 {         font-size: 3.2em;         line-height: 1.1;       }              button {         border-radius: 8px;         border: 1px solid transparent;         padding: 0.6em 1.2em;         font-size: 1em;         font-weight: 500;         font-family: inherit;         background-color: #1a1a1a;         cursor: pointer;         transition: border-color 0.25s;       }       button:hover {         border-color: #646cff;       }       button:focus,       button:focus-visible {         outline: 4px auto -webkit-focus-ring-color;       }              @media (prefers-color-scheme: light) {         :root {           color: #213547;           background-color: #ffffff;         }         a:hover {           color: #747bff;         }         button {           background-color: #f9f9f9;         }       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\src\main.tsx`
       
       ```tsx
       import { StrictMode } from 'react'       import { createRoot } from 'react-dom/client'       import './index.css'       import App from './App.tsx'              createRoot(document.getElementById('root')!).render(         <StrictMode>           <App />         </StrictMode>,       )       
       ```
       
       ---
       
       ## Файл: `frontend\app\tsconfig.app.json`
       
       ```json
       {         "compilerOptions": {           "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.app.tsbuildinfo",           "target": "ES2022",           "useDefineForClassFields": true,           "lib": ["ES2022", "DOM", "DOM.Iterable"],           "module": "ESNext",           "types": ["vite/client"],           "skipLibCheck": true,                  /* Bundler mode */           "moduleResolution": "bundler",           "allowImportingTsExtensions": true,           "verbatimModuleSyntax": true,           "moduleDetection": "force",           "noEmit": true,           "jsx": "react-jsx",                  /* Linting */           "strict": true,           "noUnusedLocals": true,           "noUnusedParameters": true,           "erasableSyntaxOnly": true,           "noFallthroughCasesInSwitch": true,           "noUncheckedSideEffectImports": true         },         "include": ["src"]       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\tsconfig.json`
       
       ```json
       {         "files": [],         "references": [           { "path": "./tsconfig.app.json" },           { "path": "./tsconfig.node.json" }         ]       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\tsconfig.node.json`
       
       ```json
       {         "compilerOptions": {           "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.node.tsbuildinfo",           "target": "ES2023",           "lib": ["ES2023"],           "module": "ESNext",           "types": ["node"],           "skipLibCheck": true,                  /* Bundler mode */           "moduleResolution": "bundler",           "allowImportingTsExtensions": true,           "verbatimModuleSyntax": true,           "moduleDetection": "force",           "noEmit": true,                  /* Linting */           "strict": true,           "noUnusedLocals": true,           "noUnusedParameters": true,           "erasableSyntaxOnly": true,           "noFallthroughCasesInSwitch": true,           "noUncheckedSideEffectImports": true         },         "include": ["vite.config.ts"]       }       
       ```
       
       ---
       
       ## Файл: `frontend\app\vite.config.ts`
       
       ```ts
       import { defineConfig } from 'vite'       import react from '@vitejs/plugin-react'              // https://vite.dev/config/       export default defineConfig({         plugins: [react()],       })       
       ```
       
       ---
       
       ## Файл: `frontend\index.html`
       
       ```html
       <!doctype html>
       <html>
       <head>
         <meta charset="utf-8">
         <meta name="viewport" content="width=device-width, initial-scale=1">
         <title>Token Investment UI (Demo)</title>
         <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css">
         <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.5/font/bootstrap-icons.css">
         <style>
           /* small custom styles to improve spacing and card look */
           body { background: #f8f9fa; }
           .app-navbar { box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
           .token-card { cursor: pointer; transition: transform .12s ease; }
           .token-card:hover { transform: translateY(-4px); }
           .small-muted { font-size: .9rem; color: #6c757d; }
           .panel { min-height: 280px; }
         </style>
       </head>
       <body>
         <div id="root" class="container mt-4"></div>
       
       <!-- React + ReactDOM via CDN for quick demo -->
       <script src="https://unpkg.com/react@17/umd/react.production.min.js"></script>
       <script src="https://unpkg.com/react-dom@17/umd/react-dom.production.min.js"></script>
       <script src="https://unpkg.com/axios/dist/axios.min.js"></script>
       <script>
       const e = React.createElement;
       
         // axios базовый URL - бекенд ожидается на localhost:8000
         axios.defaults.baseURL = 'http://localhost:8000';
       
       function LoginForm({onLogin}){
         const [username, setUsername] = React.useState('');
         const [password, setPassword] = React.useState('');
         const [msg, setMsg] = React.useState('');
       
         function doLogin(){
           setMsg('Выполняется вход...');
           axios.post('/api/auth/token/', {username, password})
             .then(r=>{
               localStorage.setItem('access', r.data.access);
               localStorage.setItem('refresh', r.data.refresh);
               setMsg('Успешно: токен сохранён в localStorage');
               onLogin();
             })
             .catch(e=>{
               setMsg('Ошибка входа: ' + (e.response?.data?.detail || e.message));
             });
         }
       
         return e('div', {className:'card p-3 mb-3'}, [
           e('h5', {className:'mb-3'}, [e('i', {className:'bi bi-person-circle me-2'}), 'Вход']),
           e('div', {className:'mb-2'}, [e('label', {className:'form-label small-muted'}, 'Имя пользователя'), e('input', {className:'form-control', value: username, onChange: (ev)=>setUsername(ev.target.value)})]),
           e('div', {className:'mb-2'}, [e('label', {className:'form-label small-muted'}, 'Пароль'), e('input', {type:'password', className:'form-control', value: password, onChange: (ev)=>setPassword(ev.target.value)})]),
           e('div', {className:'d-flex justify-content-between align-items-center'}, [e('button', {className:'btn btn-success', onClick: doLogin}, [e('i', {className:'bi bi-box-arrow-in-right me-1'}), 'Войти']), e('div', {className:'text-muted small'}, msg)]),
         ]);
       }
       
       function TokenList({onSelect}){
         const [tokens, setTokens] = React.useState([]);
         const [loading, setLoading] = React.useState(false);
         const [msg, setMsg] = React.useState('');
       
         function load(){
           setLoading(true); setMsg('Загрузка...');
           axios.get('/api/tokens/')
             .then(r=>{ setTokens(r.data.results || r.data); setMsg(''); })
             .catch(e=> setMsg('Ошибка при загрузке: ' + (e.response?.data?.detail || e.message)))
             .finally(()=>setLoading(false));
         }
       
         React.useEffect(()=>{ load(); }, []);
       
         return e('div', {className:'card p-3 mb-3 panel'}, [
           e('h5', {className:'mb-3'}, 'Список токенов'),
           loading ? e('div', {className:'text-center py-4'}, e('div', {className:'spinner-border text-primary', role:'status'}, e('span', {className:'visually-hidden'}, 'Загрузка')))
             : e('div', {className:'row g-2'}, tokens.map(t=>
               e('div', {key: t.id, className:'col-12'}, e('div', {className:'d-flex align-items-center token-card p-2 bg-white shadow-sm rounded'}, [
                 e('div', {className:'flex-grow-1'}, [e('div', {className:'h6 mb-0'}, t.name || ('Токен ' + t.id)), e('div', {className:'small-muted'}, 'Цена: ' + (t.price || t.current_price || '—'))]),
                 e('div', {}, [e('button', {className:'btn btn-sm btn-outline-primary', onClick: ()=>onSelect(t.id)}, [e('i', {className:'bi bi-eye me-1'}), 'Открыть'])])
               ]))) ),
         e('div', {className:'mt-3 d-flex justify-content-between align-items-center'}, [e('div', {className:'text-danger small'}, msg), e('button', {className:'btn btn-outline-secondary btn-sm', onClick: load}, [e('i', {className:'bi bi-arrow-clockwise me-1'}), 'Обновить'])])
         ]);
       }
       
       function TokenDetails({tokenId}){
         const [token, setToken] = React.useState(null);
         const [price, setPrice] = React.useState('');
         const [msg, setMsg] = React.useState('');
       
         React.useEffect(()=>{
           if (!tokenId) return;
           setMsg('Загрузка...');
           axios.get('/api/tokens/' + tokenId + '/')
             .then(r=>{ setToken(r.data); setPrice(r.data.current_price || ''); setMsg(''); })
             .catch(e=> setMsg('Ошибка: ' + (e.response?.data?.detail || e.message)));
         }, [tokenId]);
       
         function updatePrice(){
           const access = localStorage.getItem('access') || '';
           if (!access) { setMsg('Требуется войти (JWT в localStorage под ключом "access")'); return }
           axios.post('/api/tokens/' + tokenId + '/update_price/', {price}, {headers: {Authorization: 'Bearer ' + access}})
             .then(r=>{ setMsg('Цена обновлена'); setToken(prev=> ({...prev, current_price: price})); })
             .catch(e=> setMsg('Ошибка: ' + (e.response?.data?.detail || e.message)));
         }
       
         if (!tokenId) return e('div', {className:'card p-3'}, 'Выберите токен');
       
         return e('div', {className:'card p-3'}, [
           e('h5', {}, token ? (token.name || ('Токен ' + token.id)) : 'Сведения'),
           token ? e('div', {}, [
             e('p', {}, 'Текущая цена: ' + (token.current_price || '—')),
             e('p', {}, 'Эмитент: ' + (token.issuer_name || token.issuer || '—')),
           ]) : null,
           e('div', {className:'form-group'}, [e('label', {}, 'Новая цена'), e('input', {className:'form-control', value: price, onChange: ev=>setPrice(ev.target.value)})]),
           e('div', {className:'d-flex gap-2'}, [e('button', {className:'btn btn-primary', onClick: updatePrice}, 'Обновить цену')]),
           e('div', {className:'mt-2 text-info'}, msg)
         ]);
       }
       
       function App(){
         const [selected, setSelected] = React.useState(null);
         const [loggedIn, setLoggedIn] = React.useState(!!localStorage.getItem('access'));
       
         function handleLogout(){ localStorage.removeItem('access'); localStorage.removeItem('refresh'); setLoggedIn(false); }
       
         return e('div', {className:''}, [
           // Navbar
           e('nav', {className:'navbar navbar-expand-lg navbar-light bg-white app-navbar mb-4'}, e('div', {className:'container-fluid'}, [
             e('a', {className:'navbar-brand fw-bold', href:'#'}, [e('i', {className:'bi bi-coin me-2 text-warning'}), 'Tockens UI']),
             e('div', {className:'d-flex align-items-center'}, [
               loggedIn ? e('div', {className:'me-2'}, e('button', {className:'btn btn-outline-danger btn-sm', onClick: handleLogout}, [e('i', {className:'bi bi-box-arrow-right me-1'}), 'Выйти'])) : null
             ])
           ])),
       
           e('div', {className:'container'}, [
             e('div', {className:'row'}, [
               e('div', {className:'col-lg-4 mb-3'}, !loggedIn ? e(LoginForm, {onLogin: ()=>setLoggedIn(true)}) : e(TokenList, {onSelect: id=>setSelected(id)})),
               e('div', {className:'col-lg-8'}, e(TokenDetails, {tokenId: selected}))
             ])
           ])
         ]);
       }
       
       ReactDOM.render(e(App), document.getElementById('root'));
       </script>
       </body>
       </html>
       ```
       
       ---
       
       ## Файл: `manage.py`
       
       ```py
       #!/usr/bin/env python
       import os
       import sys
       
       if __name__ == '__main__':
           os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
           try:
               from django.core.management import execute_from_command_line
           except ImportError as exc:
               raise ImportError(
                   "Couldn't import Django. Are you sure it's installed and available on your PYTHONPATH environment variable?"
               ) from exc
           execute_from_command_line(sys.argv)
       
       ```
       
       ---
       
       ## Файл: `README.md`
       
       ```md
       # Django Token Investment              Полноценное учебное приложение для демонстрации защищённой клиент‑серверной системы инвестиций в токены. Проект включает элементы серверной логики (ORM + хранимые процедуры), аудит, бэкапы, API, клиентский прототип и тесты.
              ## Состав предметной области       Основные сущности (все представлены в `tokens/models.py`):
       - **Issuer / Label / Investor / Token / Holding / Transaction / PriceHistory** — базовый цикл эмиссии и продаж.       - **UserProfile** — связывает Django‑пользователя с ролью и доменным объектом.
       - **UserPreference** — серверное хранилище тем, форматов дат/чисел, размера страниц, горячих клавиш и сохранённых фильтров.
       - **TokenOrder** — заявки лейблов и инвесторов (покупка/продажа); служат входом для процедур и аналитики.
       - **DividendSchedule / DividendPayout** — расписание начислений и фактические выплаты процентов инвесторам.
       - **AnalyticsSnapshot** — материал для отчётов и визуализаций (агрегаты по токенам).
              Отчётные представления (`sql/business_operations.sql`):       - `token_performance_view` — текущие остатки лейблов/инвесторов и рыночная стоимость портфеля.
       - `investor_dividend_view` — свод по выплаченным дивидендам.
              ## Быстрый старт (PowerShell, SQLite по умолчанию)
       ```powershell       python -m venv .venv       .\.venv\Scripts\Activate.ps1       pip install -r requirements.txt       python manage.py migrate       python manage.py createsuperuser       python manage.py runserver       ```       UI‑демо: получив JWT (`POST /api/auth/token/`), сохраните `access` в `localStorage` и откройте `frontend/index.html` (например, `python -m http.server 3000` из каталога `frontend`).
              ## Postgres и миграции
       Хранимые процедуры/VIEW применяются только при работе с PostgreSQL (используются из API и management-команд). Настройка окружения через переменные:
       ```powershell
       $env:DATABASE_HOST = 'localhost'
       $env:DATABASE_NAME = 'tokensdb'
       $env:DATABASE_USER = 'postgres'       $env:DATABASE_PASSWORD = 'postgres'       python manage.py migrate --noinput       ```       Используемые процедуры (см. `sql/business_operations.sql`):       1. `sp_issue_tokens` — атомарное размещение токенов эмитента лейблу.       2. `sp_label_sell_tokens` — продажа лейблом инвестору с обновлением остатков и журнала.
       3. `sp_run_dividend_schedule` — начисление процентов всем инвесторам по расписанию.
              При работе через ORM код автоматически переключается на эти процедуры, если `connection.vendor == 'postgresql'`. Управляемый запуск расписаний доступен:
       ```powershell       python manage.py run_dividend_schedule <schedule_id>       ```       и по API `POST /api/dividend-schedules/{id}/execute/` (для роли Issuer).              ## API
       Базовое пространство `/api/` (см. `tokens/urls.py`). Дополнительно к CRUD по основным моделям доступны:
       - `/api/user-preferences/` — сохранение настроек интерфейса (горячие клавиши, тема, фильтры).
       - `/api/orders/` — заявки лейблов/инвесторов.
       - `/api/dividend-schedules/` (+ `/execute/`) и `/api/dividend-payouts/`.       - `/api/analytics-snapshots/` — готовые к выгрузке срезы для отчётов.
              JWT: `POST /api/auth/token/`, `POST /api/auth/token/refresh/`. Профиль — `GET /api/auth/me/`. Дашборды по ролям находятся в `/api/dashboard/*`.
              ## Тестирование       Команда `python manage.py test` покрывает базовые e2e‑сценарии (эмиссия → продажа → портфель), работу настроек/ордеров и выполнение дивидендов. Расширяйте `tokens/tests.py` под собственные кейсы.
              ## Бэкапы и восстановление       PowerShell‑скрипты в `scripts/`:
       - `scripts/backup.ps1` — создание дампа БД (для Postgres — `pg_dump`, для SQLite — копия файла).
       - `scripts/restore.ps1` — восстановление из дампа.
       Регламент: описывайте частоту и места хранения дампов в README_LOCAL или пояснительной записке, демонстрируйте восстановление на стенде.
              ## Документация       - `README_LOCAL.md` — зачистка под локальный запуск и регламенты (Postgres/Docker, секреты, backup/restore).
       - Пояснительная записка (структура из задания) должна ссылаться на: ER‑диаграмму, словарь данных, меры защиты (RBAC, аудит, шифрование), план тестирования, регламент резервных копий.
              ## Полезные команды       ```powershell
       # загрузка демонстрационных данных       python manage.py seed_demo              # бэкап / восстановление       .\scripts\backup.ps1       .\scripts\restore.ps1
              # запуск начисления дивидендов через ORM/процедуру
       python manage.py run_dividend_schedule 1       ```              Следите за обновлением переменных окружения (`.env`, `.env.example`), параметров JWT/CORS и зафиксируйте изменения в Git с понятной историей (требование курсового проекта).
       ```
       
       ---
       
       ## Файл: `README_LOCAL.md`
       
       ```md
       # Локальный запуск и эксплуатация              ## 1. Базовая настройка окружения       ```powershell       python -m venv .venv       .\.venv\Scripts\Activate.ps1       pip install -r requirements.txt       ```       Скрипт `.\scripts\run_local.ps1` автоматизирует создание виртуального окружения, установку зависимостей и запуск `python manage.py runserver` на `http://127.0.0.1:8000`.
              ## 2. Переменные окружения       Основной файл `.env` создаётся из `.env.example`. Минимальный набор для PostgreSQL:
       ```properties
       DATABASE_HOST=localhost       DATABASE_NAME=tokensdb       DATABASE_USER=postgres       DATABASE_PASSWORD=postgres       ```       *SQLite используется автоматически, если переменные не заданы.*
              ## 3. Миграции и хранимые процедуры       ```powershell
       python manage.py migrate
       ```       Команда применяет все ORM‑миграции и, при подключении к PostgreSQL, разворачивает SQL из `tokens/migrations/0004_business_sql.py`, в том числе `sp_issue_tokens`, `sp_label_sell_tokens`, `sp_run_dividend_schedule` и VIEW `token_performance_view`, `investor_dividend_view`.
              Проверка на стенде: выполните `python manage.py run_dividend_schedule <id>` и убедитесь, что в `tokens_dividendpayout` появились записи.
              ## 4. Доступы и роли       - Superuser создаётся через `python manage.py createsuperuser`.
       - Остальные пользователи регистрируются через `/api/auth/register/` с ролью `issuer|label|investor`. Права в API контролируются `tokens/permissions.py`.
              ## 5. Бэкапы/restore
       Скрипты PowerShell:
       - `.\scripts\backup.ps1` — формирует дамп (для SQLite копия `db.sqlite3`, для PostgreSQL использует `pg_dump` с параметрами из `.env`).
       - `.\scripts\restore.ps1` — разворачивает дамп, затем автоматически запускает `python manage.py migrate` и `python manage.py runserver` (при необходимости можно закомментировать).
              Рекомендуемый регламент: ежедневные инкрементальные бэкапы + еженедельный полный; хранение на отдельном диске/облаке; ежемесячная проверка восстановления на тестовом сервере.              ## 6. Полезные команды       ```powershell
       # загрузка демо-данных       python manage.py seed_demo              # выполнение дивидендного расписания       python manage.py run_dividend_schedule 1
              # экспорт/импорт можно дополнять своими скриптами в каталоге scripts/
       ```              ## 7. Клиент и отчёты       - Демо UI: `frontend/index.html` (локальный сервер `python -m http.server 3000`).
       - Отчётные данные доступны через `/api/analytics-snapshots/`, `token_performance_view`, `investor_dividend_view` (подключайтесь напрямую из BI‑инструментов или экспортируйте CSV через API).
              ## 8. Пояснительная записка       При подготовке курсового материала зафиксируйте:       - ER‑диаграмму из `Диаграмма без названия.drawio.pdf`,
       - описание процедур/триггеров, мер защиты, backup/restore,
       - тест-план и журналы прогонов (`python manage.py test`, отчёты по SQL-инъекциям и т.п.).
              История Git должна отражать ключевые этапы (анализ, проектирование, реализация, тестирование, документирование).
       
       ```
       
       ---
       
       ## Файл: `reports\full_code_appendix.md`
       
       ```md
       
       ```
       
       ---
       
       ## Файл: `rewrite_dashboard.py`
       
       ```py
       from pathlib import Path       content = '''       REPLACE_ME       '''       Path('tokens/templates/tokens/issuer_dashboard.html').write_text(content, encoding='utf-8')
       
       ```
       
       ---
       
       ## Файл: `scripts\backup.ps1`
       
       ```ps1
       Param(
           [string]$OutFile = "backup.dump",
           [string]$DbHost = $env:DATABASE_HOST -or 'localhost',
           [string]$DbUser = $env:DATABASE_USER -or 'postgres',
           [string]$DbName = $env:DATABASE_NAME -or 'tokensdb'
       )
       
       Write-Host "Creating backup $OutFile from $DbHost/$DbName as $DbUser"
       $env:PGPASSWORD = $env:DATABASE_PASSWORD
       & pg_dump -h $DbHost -U $DbUser -F c -b -v -f $OutFile $DbName
       
       ```
       
       ---
       
       ## Файл: `scripts\generate_architecture.py`
       
       ```py
       """       Generate an architecture diagram that reflects the actual Tockens setup:       - React SPA (Vite dev server) -> Django + DRF (runserver/gunicorn)       - WhiteNoise serves built static       - DB: SQLite by default, PostgreSQL optional (with stored procedures/views)       - Admin surfaces: Django admin; pgAdmin only when PostgreSQL is used.       Output: staticfiles/architecture.png       """              from pathlib import Path       from PIL import Image, ImageDraw, ImageFont                     ROOT = Path(__file__).resolve().parent.parent       OUT_PATH = ROOT / "staticfiles" / "architecture.png"       OUT_PATH.parent.mkdir(exist_ok=True)                     def load_font(candidates, size):           for path in candidates:               try:                   return ImageFont.truetype(path, size)               except Exception:                   continue           return ImageFont.load_default()                     TITLE_FONT = load_font(           [               "C:/Windows/Fonts/Georgia.ttf",               "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",           ],           42,       )       BODY_FONT = load_font(           [               "C:/Windows/Fonts/arial.ttf",               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",           ],           22,       )       SMALL_FONT = load_font(           [               "C:/Windows/Fonts/arial.ttf",               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",           ],           18,       )              COLORS = {           "bg": "#f5f7fb",           "box": "#ffffff",           "border": "#9aa3b5",           "text": "#1b1f29",           "muted": "#4a5668",           "label": "#c9ced8",           "arrow": "#111111",           "accent": "#7f75e6",       }                     def draw_box(draw, box, text):           draw.rectangle(box, outline=COLORS["border"], width=3, fill=COLORS["box"])           x0, y0, x1, y1 = box           w = x1 - x0           h = y1 - y0           lines = text.split("\n")           total_h = 0           line_sizes = []           for line in lines:               _, _, lw, lh = draw.textbbox((0, 0), line, font=BODY_FONT)               line_sizes.append((lw, lh))               total_h += lh           total_h += (len(lines) - 1) * 6           cur_y = y0 + (h - total_h) // 2           for (line, (lw, lh)) in zip(lines, line_sizes):               cur_x = x0 + (w - lw) // 2               draw.text((cur_x, cur_y), line, font=BODY_FONT, fill=COLORS["text"])               cur_y += lh + 6                     def draw_arrow(draw, start, end, dash=False, label=None, color=None):           if dash:               # dashed line               dash_len = 8               gap = 6               dx = end[0] - start[0]               dy = end[1] - start[1]               dist = (dx**2 + dy**2) ** 0.5               steps = int(dist // (dash_len + gap))               for i in range(steps + 1):                   t0 = i * (dash_len + gap) / dist if dist else 0                   t1 = min(t0 + dash_len / dist, 1)                   x0 = start[0] + dx * t0                   y0 = start[1] + dy * t0                   x1 = start[0] + dx * t1                   y1 = start[1] + dy * t1                   draw.line([(x0, y0), (x1, y1)], fill=color or COLORS["arrow"], width=3)           else:               draw.line([start, end], fill=color or COLORS["arrow"], width=3)                  # arrow head           head_len = 12           head_width = 8           dx = end[0] - start[0]           dy = end[1] - start[1]           dist = max((dx**2 + dy**2) ** 0.5, 0.001)           ux, uy = dx / dist, dy / dist           left = (end[0] - ux * head_len - uy * head_width, end[1] - uy * head_len + ux * head_width)           right = (end[0] - ux * head_len + uy * head_width, end[1] - uy * head_len - ux * head_width)           draw.polygon([end, left, right], fill=color or COLORS["arrow"])                  if label:               # place label at mid               mid = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2)               draw_label(draw, mid, label)                     def draw_label(draw, center, text):           pad_x, pad_y = 8, 4           _, _, tw, th = draw.textbbox((0, 0), text, font=SMALL_FONT)           box = (               center[0] - tw / 2 - pad_x,               center[1] - th / 2 - pad_y,               center[0] + tw / 2 + pad_x,               center[1] + th / 2 + pad_y,           )           draw.rectangle(box, fill=COLORS["label"], outline=COLORS["border"])           draw.text((box[0] + pad_x, box[1] + pad_y), text, font=SMALL_FONT, fill=COLORS["text"])                     def main():           img = Image.new("RGB", (1400, 900), COLORS["bg"])           d = ImageDraw.Draw(img)                  title = "Архитектура Tockens (факт: Django + React SPA + SQLite/PostgreSQL)"           d.text((30, 20), title, font=TITLE_FONT, fill=COLORS["text"])                  # Define boxes (x0, y0, x1, y1)           client_box = (80, 120, 420, 210)           vite_box = (80, 230, 420, 300)           backend_box = (520, 170, 940, 280)           static_box = (520, 320, 940, 400)           admin_box = (1020, 170, 1320, 240)           db_sqlite_box = (520, 520, 800, 610)           db_pg_box = (880, 520, 1200, 610)           sp_box = (880, 640, 1200, 730)           pgadmin_box = (1020, 400, 1320, 470)                  draw_box(d, client_box, "Клиентское приложение\nReact SPA (build)")           draw_box(d, vite_box, "Vite dev server\n:5173 (локальная разработка)")           draw_box(d, backend_box, "Django + DRF\nrunserver :8000 (dev)\nGunicorn (prod)\nJWT + Session auth\nCORS/REST JSON")           draw_box(d, static_box, "WhiteNoise /static\nСтатика: React build + brandbook\nCompressedManifest")           draw_box(d, admin_box, "Django Admin\n/ admin")           draw_box(d, db_sqlite_box, "SQLite (по умолчанию)\nфайл db.sqlite3")           draw_box(d, db_pg_box, "PostgreSQL (если заданы env)\nDATABASE_HOST/USER/NAME/PASSWORD")           draw_box(d, sp_box, "Хранимые процедуры/VIEW (PostgreSQL)\nsp_issue_tokens\nsp_label_sell_tokens\nsp_run_dividend_schedule\n+ аналитические VIEW")           draw_box(d, pgadmin_box, "pgAdmin (опционально)\nport 5050")                  # Arrows and labels           # SPA build served by Django/WhiteNoise           draw_arrow(d, (client_box[2], (client_box[1] + client_box[3]) / 2), (backend_box[0], backend_box[1] + 10), label="HTTP :8000")           draw_arrow(d, (vite_box[2], (vite_box[1] + vite_box[3]) / 2), (client_box[0], (client_box[1] + client_box[3]) / 2), label="Dev proxy :5173", dash=True)           draw_arrow(d, ((backend_box[0] + backend_box[2]) / 2, backend_box[3]), ((static_box[0] + static_box[2]) / 2, static_box[1]), dash=True, label="WhiteNoise")           draw_arrow(d, ((backend_box[0] + backend_box[2]) / 2, backend_box[3]), ((db_sqlite_box[0] + db_sqlite_box[2]) / 2, db_sqlite_box[1]), label="ORM")           draw_arrow(d, ((backend_box[0] + backend_box[2]) / 2 + 120, backend_box[3]), ((db_pg_box[0] + db_pg_box[2]) / 2, db_pg_box[1]), label="TCP 5432")           draw_arrow(d, ((db_pg_box[0] + db_pg_box[2]) / 2, db_pg_box[3]), ((sp_box[0] + sp_box[2]) / 2, sp_box[1]), label="CALL proc")           draw_arrow(d, ((pgadmin_box[0] + pgadmin_box[2]) / 2, pgadmin_box[3]), ((db_pg_box[0] + db_pg_box[2]) / 2, db_pg_box[1]), label="TCP 5432")           draw_arrow(d, ((backend_box[2]), backend_box[2] - 260), (admin_box[0], (admin_box[1] + admin_box[3]) / 2), dash=True, label="STAFF auth")                  img.save(OUT_PATH)           print(f"Created {OUT_PATH.relative_to(ROOT)}")                  img.save(OUT_PATH)           print(f"Created {OUT_PATH.relative_to(ROOT)}")                     if __name__ == "__main__":           main()       
       ```
       
       ---
       
       ## Файл: `scripts\generate_brandbook.py`
       
       ```py
       """       Generate light and dark one-page brandbook images for the Tockens project.       Uses Pillow only; no external assets or internet required.       """              from pathlib import Path       from PIL import Image, ImageDraw, ImageFont, ImageColor                     ROOT = Path(__file__).resolve().parent.parent       OUT_DIR = ROOT / "staticfiles"       OUT_DIR.mkdir(exist_ok=True)                     def load_font(candidates, size):           """Try a list of font paths/names; fall back to default."""           for path in candidates:               try:                   return ImageFont.truetype(path, size)               except Exception:                   continue           return ImageFont.load_default()                     SERIF_FONT = load_font(           [               "C:/Windows/Fonts/Georgia.ttf",               "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",           ],           48,       )       SANS_FONT = load_font(           [               "C:/Windows/Fonts/arial.ttf",               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",           ],           26,       )       SMALL_FONT = load_font(           [               "C:/Windows/Fonts/arial.ttf",               "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",           ],           20,       )       MONO_FONT = load_font(           [               "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",               "C:/Windows/Fonts/consola.ttf",           ],
           20,       )                     THEMES = {
           # Светлая версия на основе интерфейса: голубые и фиолетовые CTA, холодные тёмные тексты.
           "light": {
               "bg": "#f4f7fb",               "text": "#0f192d",               "muted": "#5c6b80",               "primary": "#0f192d",               "accent": "#7f75e6",   # фиолетовый CTA               "accent_alt": "#5cb7ff",  # голубой CTA               "danger": "#f2777f",               "secondary": "#1f2c3d",               "surface": "#ffffff",               "swatches": [                   ("Deep Navy", "#0f192d"),                   ("Card Navy", "#0f1d2c"),                   ("Accent Purple", "#7f75e6"),                   ("Accent Blue", "#5cb7ff"),                   ("Coral", "#f2777f"),                   ("Mint Success", "#00a777"),                   ("Muted Gray", "#5c6b80"),
               ],           },           # Тёмная версия близкая к дашборду: глубокие синие карточки + акценты.           "dark": {
               "bg": "#0d1322",               "text": "#f4f7fb",               "muted": "#9cb1c8",               "primary": "#f4f7fb",               "accent": "#7f75e6",     # фиолетовая кнопка               "accent_alt": "#5cb7ff", # голубая кнопка               "danger": "#f2777f",               "secondary": "#1c2b3f",               "surface": "#101c2b",               "swatches": [                   ("Background", "#0d1322"),                   ("Card Navy", "#101c2b"),                   ("Accent Purple", "#7f75e6"),                   ("Accent Blue", "#5cb7ff"),                   ("Coral", "#f2777f"),                   ("Mint Success", "#00a777"),                   ("Muted Gray", "#9cb1c8"),               ],           },       }                     def draw_heading(draw, text, pos, font, color):           draw.text(pos, text, font=font, fill=color)           _, _, _, h = draw.textbbox(pos, text, font=font)           return h + 16                     def draw_palette(draw, start_x, y, swatches, text_color, label_font, mono_font):           box_w, box_h = 180, 70           gap = 24           x = start_x           for name, color in swatches:               draw.rectangle([x, y, x + box_w, y + box_h], fill=color, outline=text_color)               label = f"{name}"               draw.text((x + 10, y + box_h + 6), label, font=label_font, fill=text_color)               rgb = ImageColor.getrgb(color)               hex_text = f"{color.upper()}  RGB {rgb[0]},{rgb[1]},{rgb[2]}"               draw.text((x + 10, y + box_h + 28), hex_text, font=mono_font, fill=text_color)               x += box_w + gap           return y + box_h + 60                     def draw_buttons(draw, x, y, theme):           primary_rect = [x, y, x + 180, y + 46]           draw.rounded_rectangle(primary_rect, radius=12, fill=theme["accent"])           draw.text((x + 20, y + 10), "Primary", font=SMALL_FONT, fill=theme["surface"])                  x2 = x + 220           secondary_rect = [x2, y, x2 + 180, y + 46]           draw.rounded_rectangle(secondary_rect, radius=12, fill=theme.get("accent_alt", theme["accent"]))           draw.text((x2 + 20, y + 10), "Secondary", font=SMALL_FONT, fill=theme["surface"])                  x3 = x2 + 220           disabled_rect = [x3, y, x3 + 180, y + 46]           draw.rounded_rectangle(disabled_rect, radius=12, fill="#445066")           draw.text((x3 + 18, y + 10), "Disabled", font=SMALL_FONT, fill="#e6e8ec")                  x4 = x3 + 220           input_rect = [x4, y, x4 + 220, y + 46]           draw.rounded_rectangle(input_rect, radius=12, outline=theme["secondary"], fill=theme["surface"], width=2)           draw.text((x4 + 16, y + 10), "support@example.com", font=SMALL_FONT, fill=theme["muted"])           return y + 70                     def draw_grid(draw, start_x, y, width, text_color):           cols = 12           gutter = 12           bar_w = 6           total_gutter = gutter * (cols + 1)           bar_area = width - total_gutter           bar_width = bar_area / cols           x = start_x + gutter           max_h = 90           for _ in range(cols):               draw.rectangle([x, y, x + bar_width, y + max_h], fill=None, outline=text_color, width=2)               x += bar_width + gutter           return y + max_h + 16                     def draw_visual_tone(draw, x, y, theme):           tone_colors = [               theme["accent"],               theme["secondary"],               "#c3b6a4",               "#f5efe6" if theme["bg"] != "#0c121a" else "#2b333f",           ]           box_w, box_h = 140, 70           gap = 16           for i, color in enumerate(tone_colors):               draw.rectangle([x + i * (box_w + gap), y, x + i * (box_w + gap) + box_w, y + box_h], fill=color, outline=theme["text"])           return y + box_h + 24                     def render(theme_name, theme):           img = Image.new("RGB", (1400, 2000), color=theme["bg"])           draw = ImageDraw.Draw(img)                  x0, y = 70, 60           y = draw_heading(draw, f"Tockens — One-Page Brandbook ({theme_name})", (x0, y), SANS_FONT, theme["text"])                  # 1. Logo           y = draw_heading(draw, "1. Логотип (вордмарк)", (x0, y), SMALL_FONT, theme["text"])           logo_font = load_font(               [                   "C:/Windows/Fonts/Georgia.ttf",                   "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf",               ],               64,           )           draw.text((x0, y), "Tockens", font=logo_font, fill=theme["accent"])           y += 84                  # 2. Palette           y = draw_heading(draw, "2. Палитра", (x0, y), SMALL_FONT, theme["text"])           y = draw_palette(draw, x0, y, theme["swatches"], theme["text"], SMALL_FONT, MONO_FONT)                  # 3. Typography           y = draw_heading(draw, "3. Типографика", (x0, y), SMALL_FONT, theme["text"])           draw.text((x0, y), "H1 — Playfair/Georgia Bold", font=SERIF_FONT, fill=theme["text"])           y += 56           draw.text((x0, y), "H2 — Arial/Inter Semibold", font=SANS_FONT, fill=theme["text"])           y += 40           draw.text((x0, y), "Body — Inter/Arial Regular · line-height 1.5 · цифры Tabular", font=SMALL_FONT, fill=theme["muted"])           y += 40                  # 4. UI Elements           y = draw_heading(draw, "4. UI-элементы", (x0, y), SMALL_FONT, theme["text"])           y = draw_buttons(draw, x0, y, theme)                  # 5. Grid           y = draw_heading(draw, "5. Сетка и отступы", (x0, y), SMALL_FONT, theme["text"])           y = draw_grid(draw, x0, y, width=1200, text_color=theme["secondary"])                  # 6. Visual tone           y = draw_heading(draw, "6. Визуальный стиль и тон", (x0, y), SMALL_FONT, theme["text"])           y = draw_visual_tone(draw, x0, y, theme)           draw.text(
               (x0, y),
               "Тон: уверенный и прозрачный. Избегаем кислотных оттенков, сохраняем чистые плоскости.",               font=SMALL_FONT,
               fill=theme["text"],           )                  out_path = OUT_DIR / f"brandbook_{theme_name}.png"           img.save(out_path)           return out_path                     def main():           outputs = []           for name, theme in THEMES.items():               outputs.append(render(name, theme))           print("Created:", ", ".join(str(p.relative_to(ROOT)) for p in outputs))                     if __name__ == "__main__":           main()       
       ```
       
       ---
       
       ## Файл: `scripts\restore.ps1`
       
       ```ps1
       Param(
           [string]$InFile = "backup.dump",
           [string]$DbHost = $env:DATABASE_HOST -or 'localhost',
           [string]$DbUser = $env:DATABASE_USER -or 'postgres',
           [string]$DbName = $env:DATABASE_NAME -or 'tokensdb'
       )
       
       Write-Host "Restoring $InFile to $DbHost/$DbName as $DbUser"
       $env:PGPASSWORD = $env:DATABASE_PASSWORD
       # create DB if not exists
       & psql -h $DbHost -U $DbUser -c "CREATE DATABASE $DbName;" 2>$null
       & pg_restore -h $DbHost -U $DbUser -d $DbName -v $InFile
       
       ```
       
       ---
       
       ## Файл: `scripts\run_local.ps1`
       
       ```ps1
       <#
       Run local development environment without Docker.
       
       This script will:
       - create a virtual environment in .venv (if missing)
       - activate it
       - install required Python packages from requirements.txt
       - apply Django migrations
       - (optionally) create a superuser interactively
       - run the development server on 127.0.0.1:8000
       
       Usage: run in PowerShell from repository root:
           .\scripts\run_local.ps1
       
       Notes:
       - By default the project will use SQLite (no Postgres required) if DATABASE_HOST is not set.
       - To use a local Postgres, set DATABASE_HOST, DATABASE_NAME, DATABASE_USER, DATABASE_PASSWORD environment variables before running.
       #>
       
       Set-StrictMode -Version Latest
       
       function Ensure-Venv {
           if (-Not (Test-Path -Path .venv)) {
               Write-Host "Creating virtual environment .venv..."
               python -m venv .venv
           } else {
               Write-Host ".venv already exists"
           }
       }
       
       function Activate-Venv {
           $activate = Join-Path -Path (Get-Location) -ChildPath ".venv\Scripts\Activate.ps1"
           if (-Not (Test-Path $activate)) {
               throw "Virtualenv activate script not found: $activate"
           }
           Write-Host "Activating virtual environment..."
           & $activate
       }
       
       Write-Host "Setting up local development environment (SQLite by default)"
       Ensure-Venv
       
       # Activate the venv in the current shell
       Activate-Venv
       
       # Load .env if present (simple KEY=VALUE parser)
       $envFile = Join-Path (Get-Location) '.env'
       if (Test-Path $envFile) {
           Write-Host "Loading environment variables from .env"
           Get-Content $envFile | ForEach-Object {
               $line = $_.Trim()
               if ($line -and -not $line.StartsWith('#')) {
                   $parts = $line -split('=',2)
                   if ($parts.Count -eq 2) {
                       $k = $parts[0].Trim()
                       $v = $parts[1].Trim()
                       if ($k) { Set-Item -Path "Env:$k" -Value $v }                   }               }           }       }       
       Write-Host "Upgrading pip and installing requirements..."
       python -m pip install --upgrade pip
       if (Test-Path requirements.txt) {
           python -m pip install -r requirements.txt
       } else {
           Write-Warning "requirements.txt not found in repository root"
       }
       
       Write-Host "Applying migrations..."
       python manage.py migrate --noinput
       
       Write-Host "You can create a superuser now (optional). Press Enter to skip or type 'y' to create:"
       $choice = Read-Host
       if ($choice -eq 'y') {
           python manage.py createsuperuser
       }
       
       Write-Host "Starting development server at http://127.0.0.1:8000"
       python manage.py runserver 0.0.0.0:8000
       
       ```
       
       ---
       
       ## Файл: `scripts\seed_demo.py`
       
       ```py
       """Seed demo data for tokens app.
       
       Run with:
           .venv\Scripts\python manage.py shell -c "exec(open('scripts/seed_demo.py').read())"
       or
           python manage.py shell -c "exec(open('scripts/seed_demo.py').read())"
       """
       from decimal import Decimal
       import django
       django.setup()
       
       from tokens.models import Issuer, Token, Label, Investor
       
       def seed():
           print('Seeding demo data...')
           issuer, _ = Issuer.objects.get_or_create(name='Acme Corp', defaults={'cash_balance': Decimal('100000.00')})
           label, _ = Label.objects.get_or_create(name='Main Label', defaults={'cash_balance': Decimal('50000.00')})
           investor1, _ = Investor.objects.get_or_create(name='Ivan Investor', defaults={'cash_balance': Decimal('10000.00')})
           investor2, _ = Investor.objects.get_or_create(name='Olga Investor', defaults={'cash_balance': Decimal('15000.00')})
       
           # Create tokens
           t1, _ = Token.objects.get_or_create(issuer=issuer, symbol='ACM', defaults={'name': 'Acme Token', 'price': Decimal('1.50'), 'max_supply': Decimal('1000000')})
           t2, _ = Token.objects.get_or_create(issuer=issuer, symbol='ACM-P', defaults={'name': 'Acme Preferred', 'price': Decimal('10.00'), 'max_supply': Decimal('500000')})
       
           # Issue some tokens to label via Issuer.sell_to_label
           try:
               issuer.sell_to_label(t1, label, quantity='1000', price_per_unit='1.00')
           except Exception as e:
               print('Issue t1:', e)
           try:
               issuer.sell_to_label(t2, label, quantity='200', price_per_unit='8.00')
           except Exception as e:
               print('Issue t2:', e)
       
           # Label sells to investors
           try:
               label.sell_to_investor(t1, investor1, quantity='100', price_per_unit='1.20')
           except Exception as e:
               print('Label->Investor1:', e)
           try:
               label.sell_to_investor(t2, investor2, quantity='20', price_per_unit='9.00')
           except Exception as e:
               print('Label->Investor2:', e)
       
           print('Seed complete.')
       
       if __name__ == '__main__':
           seed()
       
       ```
       
       ---
       
       ## Файл: `sql\audit_function_and_triggers.sql`
       
       ```sql
       -- Create audit table
       CREATE TABLE IF NOT EXISTS audit_log (
         id bigserial PRIMARY KEY,
         username text,
         action text,
         table_name text,
         row_id text,
         changed_at timestamptz DEFAULT now(),
         before_data jsonb,
         after_data jsonb
       );
       
       -- Audit function (generic)
       CREATE OR REPLACE FUNCTION audit_if_changed() RETURNS trigger AS $$
       BEGIN
         IF TG_OP = 'DELETE' THEN
           INSERT INTO audit_log(username, action, table_name, row_id, before_data, after_data)
           VALUES (current_setting('app.current_user', true), TG_OP, TG_TABLE_NAME, OLD.id::text, to_jsonb(OLD), NULL);
           RETURN OLD;
         ELSIF TG_OP = 'UPDATE' THEN
           INSERT INTO audit_log(username, action, table_name, row_id, before_data, after_data)
           VALUES (current_setting('app.current_user', true), TG_OP, TG_TABLE_NAME, NEW.id::text, to_jsonb(OLD), to_jsonb(NEW));
           RETURN NEW;
         ELSIF TG_OP = 'INSERT' THEN
           INSERT INTO audit_log(username, action, table_name, row_id, before_data, after_data)
           VALUES (current_setting('app.current_user', true), TG_OP, TG_TABLE_NAME, NEW.id::text, NULL, to_jsonb(NEW));
           RETURN NEW;
         END IF;
         RETURN NULL;
       END;
       $$ LANGUAGE plpgsql;
       
       -- Create triggers for key tables (tokens_token, tokens_holding, tokens_transaction, tokens_pricehistory)
       DO $$
       BEGIN
         IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_token') THEN
           EXECUTE 'CREATE TRIGGER trg_audit_tokens_token AFTER INSERT OR UPDATE OR DELETE ON tokens_token FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
         END IF;
         IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_holding') THEN
           EXECUTE 'CREATE TRIGGER trg_audit_tokens_holding AFTER INSERT OR UPDATE OR DELETE ON tokens_holding FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
         END IF;
         IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_transaction') THEN
           EXECUTE 'CREATE TRIGGER trg_audit_tokens_transaction AFTER INSERT OR UPDATE OR DELETE ON tokens_transaction FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
         END IF;
         IF NOT EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_pricehistory') THEN
           EXECUTE 'CREATE TRIGGER trg_audit_tokens_pricehistory AFTER INSERT OR UPDATE OR DELETE ON tokens_pricehistory FOR EACH ROW EXECUTE FUNCTION audit_if_changed();';
         END IF;
       END;
       $$;
       
       -- Note: reverse (dropping triggers/function/table) is handled in migration reverse_sql
       
       ```
       
       ---
       
       ## Файл: `sql\business_operations.sql`
       
       ```sql
       -- Stored procedures and reporting views for business operations.              CREATE OR REPLACE FUNCTION sp_issue_tokens(           p_issuer_id bigint,           p_token_id bigint,           p_label_id bigint,           p_quantity numeric,           p_price_per_unit numeric       ) RETURNS void AS $$       DECLARE           v_token tokens_token;           v_total numeric := p_quantity * p_price_per_unit;       BEGIN           SELECT * INTO v_token FROM tokens_token WHERE id = p_token_id FOR UPDATE;           IF NOT FOUND THEN               RAISE EXCEPTION 'Token % not found', p_token_id;           END IF;           IF v_token.issuer_id <> p_issuer_id THEN               RAISE EXCEPTION 'Issuer % does not own token %', p_issuer_id, p_token_id;           END IF;           IF v_token.max_supply IS NOT NULL AND v_token.total_minted + p_quantity > v_token.max_supply THEN               RAISE EXCEPTION 'Max supply exceeded for token %', v_token.symbol;           END IF;                  UPDATE tokens_label              SET cash_balance = cash_balance - v_total            WHERE id = p_label_id;           IF NOT FOUND THEN               RAISE EXCEPTION 'Label % not found', p_label_id;           END IF;                  UPDATE tokens_issuer              SET cash_balance = cash_balance + v_total            WHERE id = p_issuer_id;                  UPDATE tokens_token              SET total_minted = total_minted + p_quantity,                  price = p_price_per_unit            WHERE id = p_token_id;                  INSERT INTO tokens_holding(token_id, label_id, quantity)           VALUES (p_token_id, p_label_id, p_quantity)           ON CONFLICT (token_id, label_id) DO UPDATE               SET quantity = tokens_holding.quantity + EXCLUDED.quantity;                  INSERT INTO tokens_transaction(token_id, tx_type, quantity, price_per_unit, from_name, to_name, created_at)           SELECT p_token_id, 'ISSUE', p_quantity, p_price_per_unit, i.name, l.name, now()           FROM tokens_issuer i, tokens_label l           WHERE i.id = p_issuer_id AND l.id = p_label_id;       END;       $$ LANGUAGE plpgsql;                     CREATE OR REPLACE FUNCTION sp_label_sell_tokens(           p_label_id bigint,           p_token_id bigint,           p_investor_id bigint,           p_quantity numeric,           p_price_per_unit numeric       ) RETURNS void AS $$       DECLARE           v_total numeric := p_quantity * p_price_per_unit;           v_quantity numeric;       BEGIN           SELECT quantity INTO v_quantity           FROM tokens_holding           WHERE token_id = p_token_id AND label_id = p_label_id           FOR UPDATE;                  IF v_quantity IS NULL OR v_quantity < p_quantity THEN               RAISE EXCEPTION 'Label % does not have enough tokens', p_label_id;           END IF;                  UPDATE tokens_holding              SET quantity = quantity - p_quantity            WHERE token_id = p_token_id AND label_id = p_label_id;                  INSERT INTO tokens_holding(token_id, investor_id, quantity)           VALUES (p_token_id, p_investor_id, p_quantity)           ON CONFLICT (token_id, investor_id) DO UPDATE               SET quantity = tokens_holding.quantity + EXCLUDED.quantity;                  UPDATE tokens_investor              SET cash_balance = cash_balance - v_total            WHERE id = p_investor_id;                  UPDATE tokens_label              SET cash_balance = cash_balance + v_total            WHERE id = p_label_id;                  INSERT INTO tokens_transaction(token_id, tx_type, quantity, price_per_unit, from_name, to_name, created_at)           SELECT p_token_id, 'LABEL_TO_INVESTOR', p_quantity, p_price_per_unit, l.name, inv.name, now()           FROM tokens_label l, tokens_investor inv           WHERE l.id = p_label_id AND inv.id = p_investor_id;       END;       $$ LANGUAGE plpgsql;                     CREATE OR REPLACE FUNCTION sp_run_dividend_schedule(p_schedule_id bigint) RETURNS void AS $$       DECLARE           v_schedule tokens_dividendschedule;           v_token_price numeric;           v_percent numeric;           rec record;           v_amount numeric;       BEGIN           SELECT * INTO v_schedule FROM tokens_dividendschedule WHERE id = p_schedule_id FOR UPDATE;           IF NOT FOUND THEN               RAISE EXCEPTION 'Dividend schedule % not found', p_schedule_id;           END IF;           IF v_schedule.status <> 'PLANNED' THEN               RAISE EXCEPTION 'Schedule % already processed', p_schedule_id;           END IF;                  SELECT price INTO v_token_price FROM tokens_token WHERE id = v_schedule.token_id;           v_percent := v_schedule.percentage / 100.0;                  FOR rec IN               SELECT investor_id, quantity               FROM tokens_holding               WHERE token_id = v_schedule.token_id                 AND investor_id IS NOT NULL           LOOP               v_amount := COALESCE(rec.quantity, 0) * v_token_price * v_percent;                      INSERT INTO tokens_dividendpayout(schedule_id, investor_id, holding_quantity, payout_amount, status, created_at)               VALUES (p_schedule_id, rec.investor_id, rec.quantity, v_amount, 'PAID', now())               ON CONFLICT (schedule_id, investor_id) DO NOTHING;                      UPDATE tokens_investor                  SET cash_balance = cash_balance + v_amount                WHERE id = rec.investor_id;           END LOOP;                  UPDATE tokens_dividendschedule              SET status = 'EXECUTED',                  executed_at = now()            WHERE id = p_schedule_id;       END;       $$ LANGUAGE plpgsql;                     CREATE OR REPLACE VIEW token_performance_view AS       SELECT           t.id AS token_id,           t.name AS token_name,           t.symbol,           t.price,           t.total_minted,           COALESCE(SUM(CASE WHEN h.label_id IS NOT NULL THEN h.quantity ELSE 0 END), 0) AS label_inventory,           COALESCE(SUM(CASE WHEN h.investor_id IS NOT NULL THEN h.quantity ELSE 0 END), 0) AS investor_inventory,           COALESCE(SUM(CASE WHEN h.investor_id IS NOT NULL THEN h.quantity ELSE 0 END), 0) * t.price AS investor_market_value       FROM tokens_token t       LEFT JOIN tokens_holding h ON h.token_id = t.id       GROUP BY t.id;                     CREATE OR REPLACE VIEW investor_dividend_view AS       SELECT           inv.id AS investor_id,           inv.name,           p.schedule_id,           sch.token_id,           tok.symbol,           SUM(p.payout_amount) AS total_payout       FROM tokens_investor inv       JOIN tokens_dividendpayout p ON p.investor_id = inv.id       JOIN tokens_dividendschedule sch ON sch.id = p.schedule_id       JOIN tokens_token tok ON tok.id = sch.token_id       GROUP BY inv.id, inv.name, p.schedule_id, sch.token_id, tok.symbol;       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\eslint.config.js`
       
       ```js
       import js from '@eslint/js'       import globals from 'globals'       import reactHooks from 'eslint-plugin-react-hooks'       import reactRefresh from 'eslint-plugin-react-refresh'       import tseslint from 'typescript-eslint'       import { defineConfig, globalIgnores } from 'eslint/config'              export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             js.configs.recommended,             tseslint.configs.recommended,             reactHooks.configs.flat.recommended,             reactRefresh.configs.vite,           ],           languageOptions: {             ecmaVersion: 2020,             globals: globals.browser,           },         },       ])       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\index.html`
       
       ```html
       <!doctype html>       <html lang="en">         <head>           <meta charset="UTF-8" />           <link rel="icon" type="image/svg+xml" href="/vite.svg" />           <meta name="viewport" content="width=device-width, initial-scale=1.0" />           <title>app</title>         </head>         <body>           <div id="root"></div>           <script type="module" src="/src/main.tsx"></script>         </body>       </html>       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\package.json`
       
       ```json
       {         "name": "app",         "private": true,         "version": "0.0.0",         "type": "module",         "scripts": {           "dev": "vite",           "build": "tsc -b && vite build",           "lint": "eslint .",           "preview": "vite preview"         },         "dependencies": {           "react": "^19.2.0",           "react-dom": "^19.2.0"         },         "devDependencies": {           "@eslint/js": "^9.39.1",           "@types/node": "^24.10.0",           "@types/react": "^19.2.2",           "@types/react-dom": "^19.2.2",           "@vitejs/plugin-react": "^5.1.0",           "autoprefixer": "^10.4.22",           "eslint": "^9.39.1",           "eslint-plugin-react-hooks": "^7.0.1",           "eslint-plugin-react-refresh": "^0.4.24",           "globals": "^16.5.0",           "postcss": "^8.5.6",           "tailwindcss": "^4.1.17",           "typescript": "~5.9.3",           "typescript-eslint": "^8.46.3",           "vite": "^7.2.2"         }       }       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\README.md`
       
       ```md
       # React + TypeScript + Vite              This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.              Currently, two official plugins are available:              - [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Babel](https://babeljs.io/) (or [oxc](https://oxc.rs) when used in [rolldown-vite](https://vite.dev/guide/rolldown)) for Fast Refresh       - [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh              ## React Compiler              The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).              ## Expanding the ESLint configuration              If you are developing a production application, we recommend updating the configuration to enable type-aware lint rules:              ```js       export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             // Other configs...                    // Remove tseslint.configs.recommended and replace with this             tseslint.configs.recommendedTypeChecked,             // Alternatively, use this for stricter rules             tseslint.configs.strictTypeChecked,             // Optionally, add this for stylistic rules             tseslint.configs.stylisticTypeChecked,                    // Other configs...           ],           languageOptions: {             parserOptions: {               project: ['./tsconfig.node.json', './tsconfig.app.json'],               tsconfigRootDir: import.meta.dirname,             },             // other options...           },         },       ])       ```              You can also install [eslint-plugin-react-x](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-x) and [eslint-plugin-react-dom](https://github.com/Rel1cx/eslint-react/tree/main/packages/plugins/eslint-plugin-react-dom) for React-specific lint rules:              ```js       // eslint.config.js       import reactX from 'eslint-plugin-react-x'       import reactDom from 'eslint-plugin-react-dom'              export default defineConfig([         globalIgnores(['dist']),         {           files: ['**/*.{ts,tsx}'],           extends: [             // Other configs...             // Enable lint rules for React             reactX.configs['recommended-typescript'],             // Enable lint rules for React DOM             reactDom.configs.recommended,           ],           languageOptions: {             parserOptions: {               project: ['./tsconfig.node.json', './tsconfig.app.json'],               tsconfigRootDir: import.meta.dirname,             },             // other options...           },         },       ])       ```       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\tsconfig.app.json`
       
       ```json
       {         "compilerOptions": {           "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.app.tsbuildinfo",           "target": "ES2022",           "useDefineForClassFields": true,           "lib": ["ES2022", "DOM", "DOM.Iterable"],           "module": "ESNext",           "types": ["vite/client"],           "skipLibCheck": true,                  /* Bundler mode */           "moduleResolution": "bundler",           "allowImportingTsExtensions": true,           "verbatimModuleSyntax": true,           "moduleDetection": "force",           "noEmit": true,           "jsx": "react-jsx",                  /* Linting */           "strict": true,           "noUnusedLocals": true,           "noUnusedParameters": true,           "erasableSyntaxOnly": true,           "noFallthroughCasesInSwitch": true,           "noUncheckedSideEffectImports": true         },         "include": ["src"]       }       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\tsconfig.json`
       
       ```json
       {         "files": [],         "references": [           { "path": "./tsconfig.app.json" },           { "path": "./tsconfig.node.json" }         ]       }       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\tsconfig.node.json`
       
       ```json
       {         "compilerOptions": {           "tsBuildInfoFile": "./node_modules/.tmp/tsconfig.node.tsbuildinfo",           "target": "ES2023",           "lib": ["ES2023"],           "module": "ESNext",           "types": ["node"],           "skipLibCheck": true,                  /* Bundler mode */           "moduleResolution": "bundler",           "allowImportingTsExtensions": true,           "verbatimModuleSyntax": true,           "moduleDetection": "force",           "noEmit": true,                  /* Linting */           "strict": true,           "noUnusedLocals": true,           "noUnusedParameters": true,           "erasableSyntaxOnly": true,           "noFallthroughCasesInSwitch": true,           "noUncheckedSideEffectImports": true         },         "include": ["vite.config.ts"]       }       
       ```
       
       ---
       
       ## Файл: `staticfiles\app\vite.config.ts`
       
       ```ts
       import { defineConfig } from 'vite'       import react from '@vitejs/plugin-react'              // https://vite.dev/config/       export default defineConfig({         plugins: [react()],       })       
       ```
       
       ---
       
       ## Файл: `staticfiles\functional_investor.mmd`
       
       ```mmd
       graph TD       classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              start["Функциональная схема — Инвестор"]:::layer
              subgraph Auth["Авторизация"]
         a_screen["Экран входа"]:::box
         a_login["Вход"]:::box
         a_register["Регистрация"]:::box         a_reset["Сброс пароля"]:::box         a_ok["Успешный вход"]:::box
         a_screen --> a_login --> a_ok
         a_screen --> a_register --> a_ok         a_screen --> a_reset       end              subgraph Profile["Профиль инвестора"]
         p_card["Профиль / контактные данные"]:::box
         p_prefs["Настройки темы, формат даты\nUserPreference"]:::box
         a_ok --> p_card --> p_prefs
       end              subgraph Catalog["Каталог токенов"]         c_list["Список токенов\nцены, активность"]:::box
         c_filters["Фильтры: цена, эмитент,\nпопулярность"]:::box
         c_history["История цен по токену\nPriceHistory"]:::box
         p_prefs --> c_list --> c_filters         c_list --> c_history       end              subgraph Purchase["Покупка токена"]         buy_select["Выбор токена\nколичество"]:::box         buy_order["Создание заявки\nTokenOrder (investor_purchase)"]:::box         buy_confirm["Оплата / подтверждение"]:::box
         c_filters --> buy_select --> buy_order --> buy_confirm
       end              subgraph Portfolio["Портфель"]         hold_view["Баланс по токенам\nHolding / InvestorBalance"]:::box         hold_value["Текущая стоимость"]:::box
         hold_tx["История сделок\nTransaction"]:::box
         buy_confirm --> hold_view --> hold_value         hold_view --> hold_tx       end              subgraph Dividends["Дивиденды"]         div_plan["Запланированные выплаты\nDividendSchedule"]:::box         div_payout["Начисленные выплаты\nDividendPayout"]:::box         hold_view --> div_plan --> div_payout       end              subgraph Cash["Деньги"]         cash_withdraw["Вывод средств"]:::box         cash_add["Пополнение счета"]:::box
         hold_view --> cash_withdraw
         hold_view --> cash_add       end              subgraph Comms["Коммуникации"]         news["Анонсы эмитентов\nAnnouncement"]:::box         support["Контакты поддержки"]:::box         p_card --> news         p_card --> support       end              start --> Auth --> Profile --> Catalog --> Purchase --> Portfolio --> Dividends       Portfolio --> Cash       Profile --> Comms              class Auth,Profile,Catalog,Purchase,Portfolio,Dividends,Cash,Comms layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\functional_issuer.mmd`
       
       ```mmd
       graph TD       classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              start["Функциональная схема — Эмитент"]:::layer
              subgraph Auth["Авторизация"]
         a_screen["Экран входа"]:::box
         a_login["Вход"]:::box
         a_reset["Сброс пароля"]:::box         a_ok["Успешный вход"]:::box
         a_fail["Ошибка входа"]:::box
         a_screen --> a_login --> a_ok         a_login --> a_fail         a_screen --> a_reset       end              subgraph Profile["Профиль эмитента"]         p_contact["Профиль / контакты"]:::box
         p_role["Роль подтверждена"]:::box
         p_settings["Настройки уведомлений"]:::box
         a_ok --> p_contact --> p_role --> p_settings
       end              subgraph Tokens["Токены и выпуск"]         t_list["Список токенов\nбазовая цена, max_supply"]:::box         t_request["Запрос на выпуск\nTokenCreationRequest"]:::box         t_approve["Одобрить / отклонить\nвыпуск"]:::box
         t_issue["Выпуск / эмиссия\nEmission + mint"]:::box
         t_history["История цен\nPriceHistory"]:::box         p_settings --> t_list --> t_request --> t_approve --> t_issue         t_list --> t_history       end              subgraph Deals["Сделки с лейблами"]
         d_offer["Продажа лейблу\nDealEmitterLabel / TokenOrder"]:::box
         d_bal["Остатки лейблов\nLabelBalance"]:::box         t_issue --> d_offer --> d_bal       end              subgraph Finance["Отчёты и выплаты"]         f_analytics["Аналитика\nAnalyticsSnapshot"]:::box         f_payouts["Дивиденды инвесторам\nDividendSchedule/Payout"]:::box         t_list --> f_analytics         t_list --> f_payouts       end              subgraph Comms["Коммуникации"]         c_news["Анонсы для лейблов/инвесторов\nAnnouncement"]:::box         p_settings --> c_news       end              start --> Auth --> Profile --> Tokens --> Deals       Tokens --> Finance       Profile --> Comms              class Auth,Profile,Tokens,Deals,Finance,Comms layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\functional_label.mmd`
       
       ```mmd
       graph TD       classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              start["Функциональная схема — Лейбл"]:::layer
              subgraph Auth["Авторизация"]
         a_screen["Экран входа"]:::box
         a_login["Вход"]:::box
         a_reset["Сброс пароля"]:::box         a_ok["Успешный вход"]:::box
         a_screen --> a_login --> a_ok
         a_screen --> a_reset       end              subgraph Profile["Профиль лейбла"]         p_card["Профиль / реквизиты"]:::box         p_primary["Назначен primary_token"]:::box         p_limits["Лимиты продаж / sales_limit"]:::box         a_ok --> p_card --> p_primary --> p_limits       end              subgraph Inventory["Токен лейбла и остатки"]         t_view["Просмотр токена\nцена, описание"]:::box
         t_buy["Покупка у эмитента\nDealEmitterLabel / TokenOrder"]:::box
         t_stock["Остатки токена\nHolding / LabelBalance"]:::box         p_primary --> t_view --> t_buy --> t_stock       end              subgraph Sales["Продажа инвесторам"]         s_create["Создать оффер инвестору\nDealLabelInvestor / TokenOrder"]:::box         s_price["Назначить цену / количество"]:::box
         s_confirm["Подтвердить сделку"]:::box
         s_portfolio["Мониторинг продаж\nLabelBalance"]:::box
         t_stock --> s_create --> s_price --> s_confirm --> s_portfolio       end
              subgraph Payouts["Дивиденды и финансы"]
         d_view["Полученные выплаты\nPayout / cash_balance"]:::box
         d_hist["История сделок\nTransaction"]:::box         s_portfolio --> d_view         s_portfolio --> d_hist       end              subgraph Comms["Коммуникации"]         c_news["Анонсы эмитента\nAnnouncement"]:::box         c_support["Контакты эмитента"]:::box
         p_card --> c_news
         p_card --> c_support       end              start --> Auth --> Profile --> Inventory --> Sales --> Payouts       Profile --> Comms              class Auth,Profile,Inventory,Sales,Payouts,Comms layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\functional_roles.mmd`
       
       ```mmd
       flowchart TB              classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              start["Функциональная схема — роли"]:::layer
              %% Общий блок авторизации       subgraph Auth[Авторизация и регистрация]
         auth_screen["Экран входа / регистрации"]:::box
         auth_login["Вход\n(issuer/label/investor)"]:::box
         auth_register["Регистрация"]:::box         auth_reset["Сброс пароля"]:::box         auth_ok["Успешный вход"]:::box
         auth_fail["Ошибка входа"]:::box
         auth_screen --> auth_login --> auth_ok         auth_screen --> auth_register --> auth_ok         auth_login --> auth_fail         auth_screen --> auth_reset       end              start --> Auth              %% Эмитент       subgraph IssuerFlow["Эмитент"]         prof_i["Профиль эмитента\nконтакт, роль"]:::box
         token_list_i["Список токенов / базовая цена"]:::box
         issue_req["Запросы на выпуск токена\n(TokenCreationRequest)"]:::box
         issue_approve["Одобрение/отклонение выпуска"]:::box
         issue_execute["Исполнение выпуска\n(Emission, mint)"]:::box
         deal_label["Продажа лейблу\nDealEmitterLabel / TokenOrder"]:::box         analytics_i["Аналитика/снепшоты\n(AnalyticsSnapshot)"]:::box         announce_i["Анонсы для лейблов/инвесторов\n(Announcement)"]:::box                auth_ok --> prof_i         prof_i --> token_list_i --> issue_req --> issue_approve --> issue_execute         token_list_i --> deal_label         token_list_i --> analytics_i         prof_i --> announce_i       end              %% Лейбл       subgraph LabelFlow["Лейбл"]         prof_l["Профиль лейбла\nprimary_token, cash_balance"]:::box         token_list_l["Токен лейбла\nцена, лимиты продаж"]:::box         buy_from_issuer["Покупка у эмитента\nDealEmitterLabel / TokenOrder"]:::box         sell_to_inv["Продажа инвестору\nDealLabelInvestor / TokenOrder"]:::box         balances_l["Остатки/балансы\nLabelBalance / Holding"]:::box         news_l["Анонсы от эмитента"]:::box
                auth_ok --> prof_l
         prof_l --> token_list_l --> buy_from_issuer         token_list_l --> sell_to_inv --> balances_l         prof_l --> news_l       end              %% Инвестор       subgraph InvestorFlow["Инвестор"]         prof_v["Профиль инвестора"]:::box         catalog_v["Каталог токенов"]:::box
         price_history["История цен\n(PriceHistory)"]:::box
         buy_v["Покупка токена у лейбла\nDealLabelInvestor / TokenOrder"]:::box         holdings_v["Портфель / Holdings\n(InvestorBalance, Holding)"]:::box         dividends_v["Дивиденды\n(DividendSchedule/Payout)"]:::box         withdraw_v["Вывод средств"]:::box
         news_v["Анонсы"]:::box
                auth_ok --> prof_v         prof_v --> catalog_v --> price_history         catalog_v --> buy_v --> holdings_v         holdings_v --> dividends_v         holdings_v --> withdraw_v         prof_v --> news_v       end              %% Инфраструктурный слой (выравнивание связей)       infra_align["API/DB слой"]:::layer
              deal_label --- infra_align       buy_from_issuer --- infra_align       sell_to_inv --- infra_align       buy_v --- infra_align       dividends_v --- infra_align       issue_execute --- infra_align       analytics_i --- infra_align              class Auth,IssuerFlow,LabelFlow,InvestorFlow layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\index.html`
       
       ```html
       <!doctype html>
       <html>
       <head>
         <meta charset="utf-8">
         <meta name="viewport" content="width=device-width, initial-scale=1">
         <title>Token Investment UI (Demo)</title>
         <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css">
         <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.5/font/bootstrap-icons.css">
         <style>
           /* small custom styles to improve spacing and card look */
           body { background: #f8f9fa; }
           .app-navbar { box-shadow: 0 2px 6px rgba(0,0,0,0.08); }
           .token-card { cursor: pointer; transition: transform .12s ease; }
           .token-card:hover { transform: translateY(-4px); }
           .small-muted { font-size: .9rem; color: #6c757d; }
           .panel { min-height: 280px; }
         </style>
       </head>
       <body>
         <div id="root" class="container mt-4"></div>
       
       <!-- React + ReactDOM via CDN for quick demo -->
       <script src="https://unpkg.com/react@17/umd/react.production.min.js"></script>
       <script src="https://unpkg.com/react-dom@17/umd/react-dom.production.min.js"></script>
       <script src="https://unpkg.com/axios/dist/axios.min.js"></script>
       <script>
       const e = React.createElement;
       
         // axios базовый URL - бекенд ожидается на localhost:8000
         axios.defaults.baseURL = 'http://localhost:8000';
       
       function LoginForm({onLogin}){
         const [username, setUsername] = React.useState('');
         const [password, setPassword] = React.useState('');
         const [msg, setMsg] = React.useState('');
       
         function doLogin(){
           setMsg('Выполняется вход...');
           axios.post('/api/auth/token/', {username, password})
             .then(r=>{
               localStorage.setItem('access', r.data.access);
               localStorage.setItem('refresh', r.data.refresh);
               setMsg('Успешно: токен сохранён в localStorage');
               onLogin();
             })
             .catch(e=>{
               setMsg('Ошибка входа: ' + (e.response?.data?.detail || e.message));
             });
         }
       
         return e('div', {className:'card p-3 mb-3'}, [
           e('h5', {className:'mb-3'}, [e('i', {className:'bi bi-person-circle me-2'}), 'Вход']),
           e('div', {className:'mb-2'}, [e('label', {className:'form-label small-muted'}, 'Имя пользователя'), e('input', {className:'form-control', value: username, onChange: (ev)=>setUsername(ev.target.value)})]),
           e('div', {className:'mb-2'}, [e('label', {className:'form-label small-muted'}, 'Пароль'), e('input', {type:'password', className:'form-control', value: password, onChange: (ev)=>setPassword(ev.target.value)})]),
           e('div', {className:'d-flex justify-content-between align-items-center'}, [e('button', {className:'btn btn-success', onClick: doLogin}, [e('i', {className:'bi bi-box-arrow-in-right me-1'}), 'Войти']), e('div', {className:'text-muted small'}, msg)]),
         ]);
       }
       
       function TokenList({onSelect}){
         const [tokens, setTokens] = React.useState([]);
         const [loading, setLoading] = React.useState(false);
         const [msg, setMsg] = React.useState('');
       
         function load(){
           setLoading(true); setMsg('Загрузка...');
           axios.get('/api/tokens/')
             .then(r=>{ setTokens(r.data.results || r.data); setMsg(''); })
             .catch(e=> setMsg('Ошибка при загрузке: ' + (e.response?.data?.detail || e.message)))
             .finally(()=>setLoading(false));
         }
       
         React.useEffect(()=>{ load(); }, []);
       
         return e('div', {className:'card p-3 mb-3 panel'}, [
           e('h5', {className:'mb-3'}, 'Список токенов'),
           loading ? e('div', {className:'text-center py-4'}, e('div', {className:'spinner-border text-primary', role:'status'}, e('span', {className:'visually-hidden'}, 'Загрузка')))
             : e('div', {className:'row g-2'}, tokens.map(t=>
               e('div', {key: t.id, className:'col-12'}, e('div', {className:'d-flex align-items-center token-card p-2 bg-white shadow-sm rounded'}, [
                 e('div', {className:'flex-grow-1'}, [e('div', {className:'h6 mb-0'}, t.name || ('Токен ' + t.id)), e('div', {className:'small-muted'}, 'Цена: ' + (t.price || t.current_price || '—'))]),
                 e('div', {}, [e('button', {className:'btn btn-sm btn-outline-primary', onClick: ()=>onSelect(t.id)}, [e('i', {className:'bi bi-eye me-1'}), 'Открыть'])])
               ]))) ),
         e('div', {className:'mt-3 d-flex justify-content-between align-items-center'}, [e('div', {className:'text-danger small'}, msg), e('button', {className:'btn btn-outline-secondary btn-sm', onClick: load}, [e('i', {className:'bi bi-arrow-clockwise me-1'}), 'Обновить'])])
         ]);
       }
       
       function TokenDetails({tokenId}){
         const [token, setToken] = React.useState(null);
         const [price, setPrice] = React.useState('');
         const [msg, setMsg] = React.useState('');
       
         React.useEffect(()=>{
           if (!tokenId) return;
           setMsg('Загрузка...');
           axios.get('/api/tokens/' + tokenId + '/')
             .then(r=>{ setToken(r.data); setPrice(r.data.current_price || ''); setMsg(''); })
             .catch(e=> setMsg('Ошибка: ' + (e.response?.data?.detail || e.message)));
         }, [tokenId]);
       
         function updatePrice(){
           const access = localStorage.getItem('access') || '';
           if (!access) { setMsg('Требуется войти (JWT в localStorage под ключом "access")'); return }
           axios.post('/api/tokens/' + tokenId + '/update_price/', {price}, {headers: {Authorization: 'Bearer ' + access}})
             .then(r=>{ setMsg('Цена обновлена'); setToken(prev=> ({...prev, current_price: price})); })
             .catch(e=> setMsg('Ошибка: ' + (e.response?.data?.detail || e.message)));
         }
       
         if (!tokenId) return e('div', {className:'card p-3'}, 'Выберите токен');
       
         return e('div', {className:'card p-3'}, [
           e('h5', {}, token ? (token.name || ('Токен ' + token.id)) : 'Сведения'),
           token ? e('div', {}, [
             e('p', {}, 'Текущая цена: ' + (token.current_price || '—')),
             e('p', {}, 'Эмитент: ' + (token.issuer_name || token.issuer || '—')),
           ]) : null,
           e('div', {className:'form-group'}, [e('label', {}, 'Новая цена'), e('input', {className:'form-control', value: price, onChange: ev=>setPrice(ev.target.value)})]),
           e('div', {className:'d-flex gap-2'}, [e('button', {className:'btn btn-primary', onClick: updatePrice}, 'Обновить цену')]),
           e('div', {className:'mt-2 text-info'}, msg)
         ]);
       }
       
       function App(){
         const [selected, setSelected] = React.useState(null);
         const [loggedIn, setLoggedIn] = React.useState(!!localStorage.getItem('access'));
       
         function handleLogout(){ localStorage.removeItem('access'); localStorage.removeItem('refresh'); setLoggedIn(false); }
       
         return e('div', {className:''}, [
           // Navbar
           e('nav', {className:'navbar navbar-expand-lg navbar-light bg-white app-navbar mb-4'}, e('div', {className:'container-fluid'}, [
             e('a', {className:'navbar-brand fw-bold', href:'#'}, [e('i', {className:'bi bi-coin me-2 text-warning'}), 'Tockens UI']),
             e('div', {className:'d-flex align-items-center'}, [
               loggedIn ? e('div', {className:'me-2'}, e('button', {className:'btn btn-outline-danger btn-sm', onClick: handleLogout}, [e('i', {className:'bi bi-box-arrow-right me-1'}), 'Выйти'])) : null
             ])
           ])),
       
           e('div', {className:'container'}, [
             e('div', {className:'row'}, [
               e('div', {className:'col-lg-4 mb-3'}, !loggedIn ? e(LoginForm, {onLogin: ()=>setLoggedIn(true)}) : e(TokenList, {onSelect: id=>setSelected(id)})),
               e('div', {className:'col-lg-8'}, e(TokenDetails, {tokenId: selected}))
             ])
           ])
         ]);
       }
       
       ReactDOM.render(e(App), document.getElementById('root'));
       </script>
       </body>
       </html>
       ```
       
       ---
       
       ## Файл: `staticfiles\physical_model.mmd`
       
       ```mmd
       erDiagram           USERS {               int id_PK               string username               string email               string password               boolean is_active               string date_joined               string last_login           }           ISSUER {               int id_PK               string name               number cash_balance           }           LABEL {               int id_PK               string name               number cash_balance               string avatar_url               number popularity_score               number profitability_score               number sales_limit               int primary_token_id               string created_at               string updated_at           }           INVESTOR {               int id_PK               string name               number cash_balance           }           TOKEN {               int id_PK               int issuer_id               string name               string symbol               number max_supply               number total_minted               number price               number base_price               boolean is_active               string created_at               string description           }           EMISSION {               int id_PK               int token_id               int issuer_id               number amount               number price_per_token               string comment               string created_at           }           DEAL_EMITTER_LABEL {               int id_PK               int token_id               int emitter_id               int label_id               number amount               number price_per_token               string created_at           }           DEAL_LABEL_INVESTOR {               int id_PK               int token_id               int label_id               int investor_id               number amount               number price_per_token               string created_at           }           LABEL_BALANCE {               int id_PK               int label_id               int token_id               number amount               string updated_at           }           INVESTOR_BALANCE {               int id_PK               int investor_id               int token_id               number amount               number invested_sum               string updated_at           }           PAYOUT {               int id_PK               int token_id               int investor_id               number amount               number percent               number payout_sum               string created_at           }           HOLDING {               int id_PK               int token_id               int label_id               int investor_id               number quantity           }           TRANSACTION {               int id_PK               int token_id               string tx_type               number quantity               number price_per_unit               string created_at               string from_name               string to_name           }           PRICE_HISTORY {               int id_PK               int token_id               number price               string created_at           }           TOKEN_ORDER {               int id_PK               int token_id               int issuer_id               int label_id               int investor_id               string order_type               string status               number quantity               number price_per_unit               int created_by_id               string notes               string created_at               string processed_at               string paid_at               number reserved_amount               number investment_amount               int investment_term_days               string payment_method               string payment_reference           }           DIVIDEND_SCHEDULE {               int id_PK               int token_id               number percentage               string scheduled_for               string description               string status               int created_by_id               string executed_at               string created_at           }           DIVIDEND_PAYOUT {               int id_PK               int schedule_id               int investor_id               number holding_quantity               number payout_amount               string status               string created_at               string paid_at           }           ANALYTICS_SNAPSHOT {               int id_PK               int token_id               string as_of               int total_labels               int total_investors               number label_inventory               number investor_inventory               number average_price               string notes               string payload               string created_at           }           ANNOUNCEMENT {               int id_PK               int issuer_id               string title               string message               string audience               string created_at           }           TOKEN_CREATION_REQUEST {               int id_PK               int issuer_id               int label_id               string token_name               string symbol               number quantity               number price               string description               string status               string created_at           }           USER_PROFILE {               int id_PK               int user_id               string role               int issuer_id               int label_id               int investor_id           }           USER_PREFERENCE {               int id_PK               int user_id               string theme               string date_format               string number_format               int page_size               string default_currency               string hotkeys               string saved_filters               string created_at               string updated_at           }                  USERS ||--o{ USER_PROFILE : has           USERS ||--o{ USER_PREFERENCE : has           ISSUER ||--o{ TOKEN : owns           ISSUER ||--o{ EMISSION : issues           ISSUER ||--o{ DEAL_EMITTER_LABEL : emitter           ISSUER ||--o{ TOKEN_ORDER : issuer           ISSUER ||--o{ ANNOUNCEMENT : posts           ISSUER ||--o{ TOKEN_CREATION_REQUEST : requests           LABEL ||--o{ DEAL_EMITTER_LABEL : label           LABEL ||--o{ DEAL_LABEL_INVESTOR : label           LABEL ||--o{ LABEL_BALANCE : balance           LABEL ||--o{ TOKEN_ORDER : label           LABEL ||--o| TOKEN_CREATION_REQUEST : optional_label           LABEL ||--o{ HOLDING : holds           INVESTOR ||--o{ DEAL_LABEL_INVESTOR : investor           INVESTOR ||--o{ INVESTOR_BALANCE : balance           INVESTOR ||--o{ TOKEN_ORDER : investor           INVESTOR ||--o{ DIVIDEND_PAYOUT : receives           INVESTOR ||--o{ PAYOUT : receives           INVESTOR ||--o{ HOLDING : holds           TOKEN ||--o{ EMISSION : has           TOKEN ||--o{ PRICE_HISTORY : price_points           TOKEN ||--o{ TRANSACTION : txs           TOKEN ||--o{ TOKEN_ORDER : orders           TOKEN ||--o{ DIVIDEND_SCHEDULE : schedules           TOKEN ||--o{ ANALYTICS_SNAPSHOT : snapshots           TOKEN ||--o{ DEAL_EMITTER_LABEL : deals_el           TOKEN ||--o{ DEAL_LABEL_INVESTOR : deals_li           TOKEN ||--o{ LABEL_BALANCE : label_bal           TOKEN ||--o{ INVESTOR_BALANCE : inv_bal           TOKEN ||--o{ PAYOUT : payouts           TOKEN ||--o{ HOLDING : holdings           TOKEN ||--o{ TOKEN_CREATION_REQUEST : creates           EMISSION }o--|| ISSUER : issuer           EMISSION }o--|| TOKEN : token           DEAL_EMITTER_LABEL }o--|| ISSUER : emitter           DEAL_EMITTER_LABEL }o--|| LABEL : label           DEAL_EMITTER_LABEL }o--|| TOKEN : token           DEAL_LABEL_INVESTOR }o--|| LABEL : label           DEAL_LABEL_INVESTOR }o--|| INVESTOR : investor           DEAL_LABEL_INVESTOR }o--|| TOKEN : token           LABEL_BALANCE }o--|| LABEL : label           LABEL_BALANCE }o--|| TOKEN : token           INVESTOR_BALANCE }o--|| INVESTOR : investor           INVESTOR_BALANCE }o--|| TOKEN : token           PAYOUT }o--|| INVESTOR : investor           PAYOUT }o--|| TOKEN : token           HOLDING }o--|| TOKEN : token           HOLDING }o--|| LABEL : label           HOLDING }o--|| INVESTOR : investor           TRANSACTION }o--|| TOKEN : token           PRICE_HISTORY }o--|| TOKEN : token           TOKEN_ORDER }o--|| TOKEN : token           TOKEN_ORDER }o--|| ISSUER : issuer           TOKEN_ORDER }o--|| LABEL : label           TOKEN_ORDER }o--|| INVESTOR : investor           TOKEN_ORDER }o--|| USERS : created_by           DIVIDEND_SCHEDULE }o--|| TOKEN : token           DIVIDEND_SCHEDULE }o--|| USERS : created_by           DIVIDEND_PAYOUT }o--|| DIVIDEND_SCHEDULE : schedule           DIVIDEND_PAYOUT }o--|| INVESTOR : investor           ANALYTICS_SNAPSHOT }o--|| TOKEN : token           ANNOUNCEMENT }o--|| ISSUER : issuer           TOKEN_CREATION_REQUEST }o--|| ISSUER : issuer           TOKEN_CREATION_REQUEST }o--|| LABEL : label           USER_PROFILE }o--|| USERS : user           USER_PROFILE }o--|| ISSUER : issuer           USER_PROFILE }o--|| LABEL : label           USER_PROFILE }o--|| INVESTOR : investor           USER_PREFERENCE }o--|| USERS : user       
       ```
       
       ---
       
       ## Файл: `staticfiles\physical_tables.mmd`
       
       ```mmd
       flowchart TB              %% USERS       subgraph USERS [USERS]         u_pk["PK: User_ID INT"]         u_username["username VARCHAR(150) UNIQUE"]         u_email["email VARCHAR(254)"]         u_password["password VARCHAR(128)"]         u_active["is_active BOOLEAN"]         u_joined["date_joined DATETIME"]         u_last_login["last_login DATETIME"]       end              %% ISSUER       subgraph ISSUER [ISSUER]         iss_pk["PK: Issuer_ID INT"]         iss_name["name VARCHAR(200)"]         iss_cash["cash_balance DECIMAL(20,2)"]       end              %% LABEL       subgraph LABEL [LABEL]         l_pk["PK: Label_ID INT"]         l_name["name VARCHAR(200)"]         l_cash["cash_balance DECIMAL(20,2)"]         l_avatar["avatar_url VARCHAR(200)"]         l_pop["popularity_score DECIMAL(10,2)"]         l_prof["profitability_score DECIMAL(10,2)"]         l_limit["sales_limit DECIMAL(20,2)"]         l_primary["FK: primary_token_id INT"]         l_created["created_at DATETIME"]         l_updated["updated_at DATETIME"]       end              %% INVESTOR       subgraph INVESTOR [INVESTOR]         inv_pk["PK: Investor_ID INT"]         inv_name["name VARCHAR(200)"]         inv_cash["cash_balance DECIMAL(20,2)"]       end              %% TOKEN       subgraph TOKEN [TOKEN]         t_pk["PK: Token_ID INT"]         t_issuer["FK: Issuer_ID INT"]         t_name["name VARCHAR(200)"]         t_symbol["symbol VARCHAR(20)"]         t_max["max_supply DECIMAL(30,8)"]         t_minted["total_minted DECIMAL(30,8)"]         t_price["price DECIMAL(20,8)"]         t_base["base_price DECIMAL(20,8)"]         t_active["is_active BOOLEAN"]         t_created["created_at DATETIME"]         t_desc["description TEXT"]       end              %% EMISSION       subgraph EMISSION [EMISSION]         em_pk["PK: Emission_ID INT"]         em_token["FK: Token_ID INT"]         em_issuer["FK: Issuer_ID INT"]         em_amount["amount DECIMAL(30,8)"]         em_price["price_per_token DECIMAL(20,8)"]         em_comment["comment VARCHAR(255)"]         em_created["created_at DATETIME"]       end              %% DEAL_EMITTER_LABEL       subgraph DEAL_EMITTER_LABEL [DealEmitterLabel]         del_pk["PK: DealEmitterLabel_ID INT"]         del_token["FK: Token_ID INT"]         del_emitter["FK: Issuer_ID INT"]         del_label["FK: Label_ID INT"]         del_amount["amount DECIMAL(30,8)"]         del_price["price_per_token DECIMAL(20,8)"]         del_created["created_at DATETIME"]       end              %% DEAL_LABEL_INVESTOR       subgraph DEAL_LABEL_INVESTOR [DealLabelInvestor]         dli_pk["PK: DealLabelInvestor_ID INT"]         dli_token["FK: Token_ID INT"]         dli_label["FK: Label_ID INT"]         dli_investor["FK: Investor_ID INT"]         dli_amount["amount DECIMAL(30,8)"]         dli_price["price_per_token DECIMAL(20,8)"]         dli_created["created_at DATETIME"]       end              %% LABEL_BALANCE       subgraph LABEL_BALANCE [LabelBalance]         lb_pk["PK: LabelBalance_ID INT"]         lb_label["FK: Label_ID INT"]         lb_token["FK: Token_ID INT"]         lb_amount["amount DECIMAL(30,8)"]         lb_updated["updated_at DATETIME"]       end              %% INVESTOR_BALANCE       subgraph INVESTOR_BALANCE [InvestorBalance]         ib_pk["PK: InvestorBalance_ID INT"]         ib_investor["FK: Investor_ID INT"]         ib_token["FK: Token_ID INT"]         ib_amount["amount DECIMAL(30,8)"]         ib_invested["invested_sum DECIMAL(20,2)"]         ib_updated["updated_at DATETIME"]       end              %% PAYOUT       subgraph PAYOUT [Payout]         p_pk["PK: Payout_ID INT"]         p_token["FK: Token_ID INT"]         p_investor["FK: Investor_ID INT"]         p_amount["amount DECIMAL(20,8)"]         p_percent["percent DECIMAL(5,2)"]         p_sum["payout_sum DECIMAL(20,2)"]         p_created["created_at DATETIME"]       end              %% HOLDING       subgraph HOLDING [Holding]         h_pk["PK: Holding_ID INT"]         h_token["FK: Token_ID INT"]         h_label["FK: Label_ID INT"]         h_investor["FK: Investor_ID INT"]         h_qty["quantity DECIMAL(30,8)"]       end              %% TRANSACTION       subgraph TRANSACTION [Transaction]         tr_pk["PK: Transaction_ID INT"]         tr_token["FK: Token_ID INT"]         tr_type["tx_type VARCHAR(40)"]         tr_qty["quantity DECIMAL(30,8)"]         tr_price["price_per_unit DECIMAL(20,8)"]         tr_created["created_at DATETIME"]         tr_from["from_name VARCHAR(200)"]         tr_to["to_name VARCHAR(200)"]       end              %% PRICE_HISTORY       subgraph PRICE_HISTORY [PriceHistory]         ph_pk["PK: PriceHistory_ID INT"]         ph_token["FK: Token_ID INT"]         ph_price["price DECIMAL(20,8)"]         ph_created["created_at DATETIME"]       end              %% TOKEN_ORDER       subgraph TOKEN_ORDER [TokenOrder]         to_pk["PK: TokenOrder_ID INT"]         to_token["FK: Token_ID INT"]         to_issuer["FK: Issuer_ID INT"]         to_label["FK: Label_ID INT"]         to_investor["FK: Investor_ID INT"]         to_type["order_type VARCHAR(32)"]         to_status["status VARCHAR(20)"]         to_qty["quantity DECIMAL(30,8)"]         to_ppu["price_per_unit DECIMAL(20,8)"]         to_created_by["created_by_id INT"]         to_notes["notes TEXT"]         to_created["created_at DATETIME"]         to_processed["processed_at DATETIME"]         to_paid["paid_at DATETIME"]         to_reserved["reserved_amount DECIMAL(30,8)"]         to_invest_amt["investment_amount DECIMAL(20,2)"]         to_invest_days["investment_term_days INT"]         to_pay_method["payment_method VARCHAR(16)"]         to_pay_ref["payment_reference VARCHAR(255)"]       end              %% DIVIDEND_SCHEDULE       subgraph DIVIDEND_SCHEDULE [DividendSchedule]         ds_pk["PK: DividendSchedule_ID INT"]         ds_token["FK: Token_ID INT"]         ds_percent["percentage DECIMAL(5,2)"]         ds_for["scheduled_for DATETIME"]         ds_desc["description VARCHAR(255)"]         ds_status["status VARCHAR(20)"]         ds_created_by["created_by_id INT"]         ds_executed["executed_at DATETIME"]         ds_created["created_at DATETIME"]       end              %% DIVIDEND_PAYOUT       subgraph DIVIDEND_PAYOUT [DividendPayout]         dp_pk["PK: DividendPayout_ID INT"]         dp_schedule["FK: DividendSchedule_ID INT"]         dp_investor["FK: Investor_ID INT"]         dp_qty["holding_quantity DECIMAL(30,8)"]         dp_amount["payout_amount DECIMAL(20,2)"]         dp_status["status VARCHAR(20)"]         dp_created["created_at DATETIME"]         dp_paid["paid_at DATETIME"]       end              %% ANALYTICS_SNAPSHOT       subgraph ANALYTICS_SNAPSHOT [AnalyticsSnapshot]         as_pk["PK: AnalyticsSnapshot_ID INT"]         as_token["FK: Token_ID INT"]         as_of["as_of DATETIME"]         as_labels["total_labels INT"]         as_investors["total_investors INT"]         as_label_inv["label_inventory DECIMAL(30,8)"]         as_invest_inv["investor_inventory DECIMAL(30,8)"]         as_avg["average_price DECIMAL(20,8)"]         as_notes["notes VARCHAR(255)"]         as_payload["payload TEXT"]         as_created["created_at DATETIME"]       end              %% ANNOUNCEMENT       subgraph ANNOUNCEMENT [Announcement]         an_pk["PK: Announcement_ID INT"]         an_issuer["FK: Issuer_ID INT"]         an_title["title VARCHAR(200)"]         an_msg["message TEXT"]         an_audience["audience VARCHAR(20)"]         an_created["created_at DATETIME"]       end              %% TOKEN_CREATION_REQUEST       subgraph TOKEN_CREATION_REQUEST [TokenCreationRequest]         tcr_pk["PK: TokenCreationRequest_ID INT"]         tcr_issuer["FK: Issuer_ID INT"]         tcr_label["FK: Label_ID INT"]         tcr_name["token_name VARCHAR(200)"]         tcr_symbol["symbol VARCHAR(20)"]         tcr_qty["quantity DECIMAL(30,8)"]         tcr_price["price DECIMAL(20,8)"]         tcr_desc["description TEXT"]         tcr_status["status VARCHAR(20)"]         tcr_created["created_at DATETIME"]       end              %% USER_PROFILE       subgraph USER_PROFILE [UserProfile]         up_pk["PK: UserProfile_ID INT"]         up_user["FK: User_ID INT"]         up_role["role VARCHAR(20)"]         up_issuer["FK: Issuer_ID INT"]         up_label["FK: Label_ID INT"]         up_investor["FK: Investor_ID INT"]       end              %% USER_PREFERENCE       subgraph USER_PREFERENCE [UserPreference]         pref_pk["PK: UserPreference_ID INT"]         pref_user["FK: User_ID INT"]         pref_theme["theme VARCHAR(20)"]         pref_date["date_format VARCHAR(20)"]         pref_number["number_format VARCHAR(20)"]         pref_page["page_size INT"]         pref_currency["default_currency VARCHAR(10)"]         pref_hotkeys["hotkeys TEXT"]         pref_filters["saved_filters TEXT"]         pref_created["created_at DATETIME"]         pref_updated["updated_at DATETIME"]       end              %% Relations       USERS --- USER_PROFILE       USERS --- USER_PREFERENCE              ISSUER --- TOKEN       ISSUER --- EMISSION       ISSUER --- DEAL_EMITTER_LABEL       ISSUER --- TOKEN_ORDER       ISSUER --- ANNOUNCEMENT       ISSUER --- TOKEN_CREATION_REQUEST              LABEL --- DEAL_EMITTER_LABEL       LABEL --- DEAL_LABEL_INVESTOR       LABEL --- LABEL_BALANCE       LABEL --- TOKEN_ORDER       LABEL --- TOKEN_CREATION_REQUEST       LABEL --- HOLDING              INVESTOR --- DEAL_LABEL_INVESTOR       INVESTOR --- INVESTOR_BALANCE       INVESTOR --- TOKEN_ORDER       INVESTOR --- DIVIDEND_PAYOUT       INVESTOR --- PAYOUT       INVESTOR --- HOLDING              TOKEN --- EMISSION       TOKEN --- PRICE_HISTORY       TOKEN --- TRANSACTION       TOKEN --- TOKEN_ORDER       TOKEN --- DIVIDEND_SCHEDULE       TOKEN --- ANALYTICS_SNAPSHOT       TOKEN --- DEAL_EMITTER_LABEL       TOKEN --- DEAL_LABEL_INVESTOR       TOKEN --- LABEL_BALANCE       TOKEN --- INVESTOR_BALANCE       TOKEN --- PAYOUT       TOKEN --- HOLDING       TOKEN --- TOKEN_CREATION_REQUEST              DIVIDEND_SCHEDULE --- DIVIDEND_PAYOUT       USER_PROFILE --- USERS       USER_PREFERENCE --- USERS       
       ```
       
       ---
       
       ## Файл: `staticfiles\structure.mmd`
       
       ```mmd
       flowchart TB              classDef layer fill:#0d1322,stroke:#0d1322,color:#f4f7fb,font-weight:bold       classDef box fill:#eef3ff,stroke:#5b7bd5,color:#0f192d       classDef infra fill:#f8f2e5,stroke:#c4a46a,color:#3a2d12       classDef ext fill:#e6f7ff,stroke:#6bb7e8,color:#0f1c2e              subgraph Clients[Клиенты / UI]         spa["React SPA (Vite dev 5173,\nbuild -> static)"]:::box         admin["Django Admin"]:::box       end              subgraph API[Django + DRF]         urls["config/urls.py\nrouter + tokens.urls"]:::box         views["tokens/views.py\nViewSets/TemplateView/SessionAuth"]:::box         serializers["tokens/serializers.py"]:::box         perms["tokens/permissions.py\nIsIssuer/IsLabel/IsInvestor"]:::box         tokens_urls["tokens/urls.py"]:::box       end              subgraph Domain[Доменные модели tokens.models]         core_models["Issuer, Label, Investor,\nToken, Holding, Transaction,\nPriceHistory, Emission"]:::box         balances["LabelBalance, InvestorBalance,\nDealEmitterLabel, DealLabelInvestor,\nTokenOrder"]:::box         dividends["DividendSchedule, DividendPayout,\nPayout"]:::box         aux["AnalyticsSnapshot, Announcement,\nTokenCreationRequest,\nUserProfile, UserPreference"]:::box       end              subgraph Infra[Инфраструктура]         gunicorn["Gunicorn / Django\n:8000"]:::infra         whitenoise["WhiteNoise /static\nSPA build + brandbook"]:::infra         sqlite["SQLite (dev)\ndb.sqlite3"]:::infra         postgres["PostgreSQL (prod)\nsp_issue_tokens\nsp_label_sell_tokens\nsp_run_dividend_schedule"]:::infra         pgadmin["pgAdmin :5050 (optional)"]:::ext       end              spa -->|REST/JSON| urls       admin --> urls              urls --> tokens_urls       tokens_urls --> views       views --> serializers       views --> perms       views --> core_models       views --> balances       views --> dividends       views --> aux       serializers --> core_models       serializers --> balances       serializers --> dividends       serializers --> aux       perms --> aux              gunicorn --> urls       whitenoise --> spa              core_models --> sqlite       balances --> sqlite       dividends --> sqlite       aux --> sqlite              core_models -. optional .-> postgres       balances -. optional .-> postgres       dividends -. optional .-> postgres       aux -. optional .-> postgres       postgres -. admin .-> pgadmin              click sqlite "local file storage"       click postgres "uses env: DATABASE_*"       click spa "frontend/app (Vite)"       click views "tokens/views.py"              class Clients,API,Domain layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\tokens_class_diagram.mmd`
       
       ```mmd
       classDiagram       direction TB              classDef entity fill:#eef3ff,stroke:#5b7bd5,stroke-width:1px,color:#111       classDef user fill:#fff3e6,stroke:#d18f3a,stroke-width:1px,color:#111              class Issuer {         +name: str         +cash_balance: decimal         +sell_to_label(token,label,qty,price)       }              class Token {         +issuer_id: FK         +name: str         +symbol: str         +max_supply: decimal?         +total_minted: decimal         +price: decimal         +base_price: decimal         +is_active: bool         +created_at: datetime         +description: text         +available_supply()       }              class Emission {         +token_id: FK         +issuer_id: FK         +amount: decimal         +price_per_token: decimal         +comment: str         +created_at: datetime       }              class DealEmitterLabel {         +token_id: FK         +emitter_id: FK         +label_id: FK         +amount: decimal         +price_per_token: decimal         +created_at: datetime       }              class DealLabelInvestor {         +token_id: FK         +label_id: FK         +investor_id: FK         +amount: decimal         +price_per_token: decimal         +created_at: datetime       }              class LabelBalance {         +label_id: FK         +token_id: FK         +amount: decimal         +updated_at: datetime       }              class InvestorBalance {         +investor_id: FK         +token_id: FK         +amount: decimal         +invested_sum: decimal         +updated_at: datetime       }              class Payout {         +token_id: FK         +investor_id: FK         +amount: decimal         +percent: decimal         +payout_sum: decimal         +created_at: datetime       }              class Label {         +name: str         +cash_balance: decimal         +avatar_url: url         +popularity_score: decimal         +profitability_score: decimal         +sales_limit: decimal         +primary_token_id: FK?         +created_at: datetime         +updated_at: datetime         +sell_to_investor(token,investor,qty,price)       }              class Investor {         +name: str         +cash_balance: decimal         +portfolio_value()       }              class Holding {         +token_id: FK         +label_id: FK?         +investor_id: FK?         +quantity: decimal       }              class Transaction {         +token_id: FK         +tx_type: ISSUE|LABEL_TO_INVESTOR         +quantity: decimal         +price_per_unit: decimal         +from_name: str?         +to_name: str?         +created_at: datetime       }              class PriceHistory {         +token_id: FK         +price: decimal         +created_at: datetime       }              class TokenOrder {         +token_id: FK         +issuer_id: FK?         +label_id: FK?         +investor_id: FK?         +order_type: LABEL_PURCHASE|INVESTOR_PURCHASE|INVESTOR_SELL         +status: NEW|APPROVED|WAIT_PAYMENT|REJECTED|FILLED         +quantity: decimal         +price_per_unit: decimal         +created_by: FK User?         +notes: text         +created_at: datetime         +processed_at: datetime?         +paid_at: datetime?         +reserved_amount: decimal         +investment_amount: decimal?         +investment_term_days: int?         +payment_method: sbp|card|other?         +payment_reference: str?         +clean()       }              class DividendSchedule {         +token_id: FK         +percentage: decimal         +scheduled_for: datetime         +description: str         +status: PLANNED|EXECUTED|CANCELLED         +created_by: FK User?         +executed_at: datetime?         +created_at: datetime         +execute_schedule()       }              class DividendPayout {         +schedule_id: FK         +investor_id: FK         +holding_quantity: decimal         +payout_amount: decimal         +status: PENDING|PAID|FAILED         +created_at: datetime         +paid_at: datetime?       }              class AnalyticsSnapshot {         +token_id: FK         +as_of: datetime         +total_labels: int         +total_investors: int         +label_inventory: decimal         +investor_inventory: decimal         +average_price: decimal         +notes: str         +payload: json         +created_at: datetime       }              class Announcement {         +issuer_id: FK         +title: str         +message: text         +audience: all|label|investor         +created_at: datetime       }              class TokenCreationRequest {         +issuer_id: FK         +label_id: FK?         +token_name: str         +symbol: str         +quantity: decimal         +price: decimal         +description: text         +status: NEW|APPROVED|REJECTED|FULFILLED         +created_at: datetime       }              class UserProfile {         +user_id: OneToOne User         +role: issuer|label|investor         +issuer_id: FK?         +label_id: FK?         +investor_id: FK?       }              class UserPreference {         +user_id: OneToOne User         +theme: light|dark         +date_format: DD.MM.YYYY|YYYY-MM-DD         +number_format: str         +page_size: int         +default_currency: str         +hotkeys: json         +saved_filters: json         +created_at: datetime         +updated_at: datetime       }              class User {         +id: int         +username: str         +email: str         +is_active: bool       }              Issuer "1" -- "*" Token : issues       Issuer "1" -- "*" Emission : records       Issuer "1" -- "*" DealEmitterLabel : emitter       Issuer "1" -- "*" TokenOrder : issuer       Issuer "1" -- "*" Announcement : publishes              Token "1" -- "*" Emission : has_emissions       Token "1" -- "*" PriceHistory : price_points       Token "1" -- "*" Holding : holdings       Token "1" -- "*" Transaction : transactions       Token "1" -- "*" TokenOrder : orders       Token "1" -- "*" DividendSchedule : dividend_plans       Token "1" -- "*" AnalyticsSnapshot : analytics       Token "1" -- "*" DealEmitterLabel : deals_emitter_label       Token "1" -- "*" DealLabelInvestor : deals_label_investor       Token "1" -- "*" LabelBalance : label_balances       Token "1" -- "*" InvestorBalance : investor_balances       Token "1" -- "*" Payout : payouts              Label "1" -- "*" Holding : inventories       Label "1" -- "*" TokenOrder : label_orders       Label "1" -- "*" DealEmitterLabel : buys_from_issuer       Label "1" -- "*" DealLabelInvestor : sells_to_investor       Label "1" -- "*" LabelBalance : balances       Label "0..1" -- "*" TokenCreationRequest : requests       Label "0..1" -- "1" Token : primary_token               Investor "1" -- "*" Holding : portfolio       Investor "1" -- "*" TokenOrder : investor_orders       Investor "1" -- "*" DealLabelInvestor : buys_from_label       Investor "1" -- "*" InvestorBalance : balances       Investor "1" -- "*" DividendPayout : dividend_receipts       Investor "1" -- "*" Payout : payouts              TokenOrder "1" -- "0..1" User : created_by       DividendSchedule "1" -- "*" DividendPayout : generates       DividendSchedule "0..1" -- "1" User : created_by       TokenCreationRequest "1" -- "1" Issuer : requested_by       TokenCreationRequest "0..1" -- "1" Label : for_label       UserProfile "1" -- "1" User : auth_user       UserProfile "0..1" -- "1" Issuer : links_issuer       UserProfile "0..1" -- "1" Label : links_label       UserProfile "0..1" -- "1" Investor : links_investor       UserPreference "1" -- "1" User : owner                     
       ```
       
       ---
       
       ## Файл: `staticfiles\ui_investor.mmd`
       
       ```mmd
       graph TD       classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              start["Вход инвестора\n(/login)"]:::box       nav["Навигация\nверхнее меню"]:::box
       dashboard["Личный кабинет инвестора\n(/investor)"]:::box
              start --> nav --> dashboard              subgraph Catalog["Каталог токенов"]         c_list["Каталог\n(/catalog)"]:::box         c_filters["Поиск и фильтры"]:::box
         c_token["Страница токена\n(/catalog/<id>)"]:::box
         c_history["История цен\nPriceHistory"]:::box
         dashboard --> c_list --> c_filters --> c_token --> c_history       end              subgraph Purchase["Покупка"]         p_select["Выбор количества"]:::box         p_order["Создание заявки\nTokenOrder"]:::box
         p_pay["Оплата / подтверждение"]:::box
         c_token --> p_select --> p_order --> p_pay
       end              subgraph Portfolio["Портфель"]         hold_view["Портфель / балансы\nHolding / InvestorBalance"]:::box         hold_value["Текущая стоимость"]:::box
         hold_tx["История сделок\nTransaction"]:::box
         dashboard --> hold_view --> hold_value         hold_view --> hold_tx       end              subgraph Dividends["Дивиденды"]         d_plan["Запланированные выплаты\nDividendSchedule"]:::box         d_payout["Полученные выплаты\nDividendPayout"]:::box         hold_view --> d_plan --> d_payout       end              subgraph Cash["Деньги"]         cash_withdraw["Вывод средств\n(/investor/withdraw)"]:::box         cash_add["Пополнение"]:::box         hold_view --> cash_withdraw         hold_view --> cash_add       end              subgraph Comms["Коммуникации"]         news["Анонсы эмитентов\n(/news)"]:::box         support["Поддержка"]:::box         dashboard --> news         dashboard --> support       end              class Catalog,Purchase,Portfolio,Dividends,Cash,Comms layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\ui_issuer.mmd`
       
       ```mmd
       graph TD       classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              start["Вход эмитента\n(/login)"]:::box       nav["Навигация\nверхнее меню"]:::box
       dashboard["Панель эмитента\n(/issuer)"]:::box              start --> nav --> dashboard              subgraph Tokens["Токены и эмиссии"]         t_list["Список токенов\n(/issuer/tokens)"]:::box         t_create["Запрос на выпуск\n(/issuer/tokens/new)"]:::box         t_approve["Одобрить/отклонить\nзапрос"]:::box
         t_emit["Исполнить выпуск\nэмиссия"]:::box
         t_prices["История цен\nPriceHistory"]:::box
         dashboard --> t_list --> t_create --> t_approve --> t_emit         t_list --> t_prices       end              subgraph Deals["Сделки с лейблами"]
         d_new["Создать сделку\n(/issuer/deals/new)"]:::box
         d_list["Список сделок\n(/issuer/deals)"]:::box         d_bal["Остатки у лейблов\nLabelBalance"]:::box         dashboard --> d_list --> d_new --> d_bal       end
              subgraph Finance["Выплаты и аналитика"]
         f_div["Дивиденды инвесторам\n(/issuer/dividends)"]:::box
         f_snap["Аналитика\n(/issuer/analytics)"]:::box         f_ann["Анонсы\n(/issuer/announcements)"]:::box         dashboard --> f_div         dashboard --> f_snap         dashboard --> f_ann       end              subgraph Profile["Профиль"]         p_view["Профиль / контакты\n(/profile)"]:::box         p_security["Смена пароля\n(/profile/security)"]:::box         dashboard --> p_view --> p_security       end              class Tokens,Deals,Finance,Profile layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\ui_label.mmd`
       
       ```mmd
       graph TD       classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              start["Вход лейбла\n(/login)"]:::box       nav["Навигация\nверхнее меню"]:::box
       dashboard["Панель лейбла\n(/label)"]:::box
              start --> nav --> dashboard              subgraph Token["Токен лейбла"]         t_view["Карточка токена\n(/label/token)"]:::box         t_buy["Покупка у эмитента\nDealEmitterLabel"]:::box         t_price["Цена / лимиты продаж"]:::box
         dashboard --> t_view --> t_buy
         t_view --> t_price       end              subgraph Sales["Продажи инвесторам"]         s_new["Создать оффер\n(/label/sell/new)"]:::box         s_list["Список продаж\n(/label/sell)"]:::box         s_balance["Остатки и балансы\nLabelBalance/Holding"]:::box         s_tx["История транзакций\nTransaction"]:::box         dashboard --> s_list --> s_new --> s_balance --> s_tx       end              subgraph Cash["Финансы"]         c_income["Выплаты полученные\nPayout"]:::box         c_analytics["Отчёты по продажам"]:::box
         dashboard --> c_income
         dashboard --> c_analytics       end              subgraph Comms["Коммуникации"]         news["Анонсы эмитентов\n(/news)"]:::box         support["Контакты эмитента"]:::box         dashboard --> news         dashboard --> support       end              subgraph Profile["Профиль"]         p_view["Профиль лейбла\n(/profile)"]:::box         p_security["Смена пароля\n(/profile/security)"]:::box         dashboard --> p_view --> p_security       end              class Token,Sales,Cash,Comms,Profile layer       
       ```
       
       ---
       
       ## Файл: `staticfiles\ui_map.mmd`
       
       ```mmd
       graph TD       classDef layer fill:#30343f,stroke:#30343f,color:#f4f7fb,font-weight:bold       classDef box fill:#f5f7fb,stroke:#7a8bbf,color:#0f192d              home["Главная / лендинг\n(/)"]:::box
       login["Вход\n(/login)"]:::box       register["Регистрация\n(/register)"]:::box       reset["Восстановление пароля\n(/reset)"]:::box
              catalog["Каталог токенов\n(/catalog)"]:::box
       catalog_search["Поиск и фильтры\nв каталоге"]:::box
       token_page["Страница токена\n(/catalog/<id>)"]:::box       price_history["История цен\nиз токена"]:::box              favorites["Избранное\n(/favorites)"]:::box              profile["Личный кабинет\n(/profile)"]:::box       profile_settings["Профиль и тема\nUserPreference"]:::box       profile_tokens["Мои токены (issuer/label)\nили портфель (investor)"]:::box       profile_security["Смена пароля\n(/profile/security)"]:::box              cart["Корзина / заявки\n(/orders/cart)"]:::box       checkout["Оплата / подтверждение\n(/orders/checkout)"]:::box       order_done["Статус заявки после оплаты\n(/orders/status)"]:::box              orders_history["История заявок\n(/orders/history)"]:::box       order_detail["Детали заявки\n(/orders/<id>)"]:::box       orders_search["Поиск заявок\n(/orders/search)"]:::box              issuer_zone["Зона эмитента\n(/issuer)"]:::box       issuer_tokens["Токены и эмиссии\n(/issuer/tokens)"]:::box       issuer_deals["Сделки с лейблами\n(/issuer/deals)"]:::box       issuer_ann["Анонсы\n(/issuer/announcements)"]:::box              label_zone["Зона лейбла\n(/label)"]:::box       label_token["Токен лейбла\n(/label/token)"]:::box       label_sell["Продажа инвесторам\n(/label/sell)"]:::box       label_bal["Баланс и остатки\n(/label/balance)"]:::box              invest_zone["Зона инвестора\n(/investor)"]:::box       invest_portfolio["Портфель\n(/investor/portfolio)"]:::box       invest_div["Дивиденды\n(/investor/dividends)"]:::box       invest_withdraw["Вывод средств\n(/investor/withdraw)"]:::box              news["Анонсы / новости\n(/news)"]:::box
              home --> catalog       home --> login       home --> register       home --> news       login --> catalog       register --> catalog       reset --> login              catalog --> catalog_search --> token_page       token_page --> price_history       catalog --> favorites              favorites --> cart       token_page --> cart       cart --> checkout --> order_done              profile --> profile_settings       profile --> profile_tokens       profile --> profile_security              profile_tokens --> issuer_zone       issuer_zone --> issuer_tokens --> issuer_deals       issuer_zone --> issuer_ann              profile_tokens --> label_zone       label_zone --> label_token --> label_sell --> label_bal              profile_tokens --> invest_zone       invest_zone --> invest_portfolio --> invest_div       invest_portfolio --> cart       invest_zone --> invest_withdraw              order_done --> orders_history       orders_history --> order_detail       order_detail --> orders_search              class Auth layer       
       ```
       
       ---
       
       ## Файл: `templates\admin\audit_log.html`
       
       ```html
       {% extends "admin/base_site.html" %}       {% load i18n %}              {% block content %}       <div id="content-main">         <h1>Audit log</h1>         <p>Shows latest records from database table <code>audit_log</code>.</p>                <div class="module aligned" style="margin-bottom: 16px;">           <h2>Filters</h2>           <form method="get" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:10px;align-items:end;">             <label>Username               <input type="text" name="username" value="{{ username_filter }}" />             </label>             <label>Table               <input type="text" name="table_name" value="{{ table_filter }}" />             </label>             <label>Action               <select name="action">                 <option value="" {% if not action_filter %}selected{% endif %}>Any</option>                 <option value="INSERT" {% if action_filter == "INSERT" %}selected{% endif %}>INSERT</option>                 <option value="UPDATE" {% if action_filter == "UPDATE" %}selected{% endif %}>UPDATE</option>                 <option value="DELETE" {% if action_filter == "DELETE" %}selected{% endif %}>DELETE</option>               </select>             </label>             <label>Limit               <input type="number" name="limit" value="{{ limit_filter }}" min="10" max="1000" />             </label>             <button type="submit" class="default">Apply</button>           </form>         </div>                {% if error_text %}           <p style="color:#b94a48;">Cannot read audit log: {{ error_text }}</p>           <p>Check that you are using PostgreSQL and migration for audit table/triggers was applied.</p>         {% else %}           <div class="module">             <table style="width:100%;border-collapse:collapse;">               <thead>                 <tr>                   <th style="text-align:left;padding:8px;">ID</th>                   <th style="text-align:left;padding:8px;">Time</th>                   <th style="text-align:left;padding:8px;">User</th>                   <th style="text-align:left;padding:8px;">Action</th>                   <th style="text-align:left;padding:8px;">Table</th>                   <th style="text-align:left;padding:8px;">Row ID</th>                   <th style="text-align:left;padding:8px;">Before</th>                   <th style="text-align:left;padding:8px;">After</th>                 </tr>               </thead>               <tbody>                 {% for row in rows %}                   <tr>                     <td style="padding:8px;vertical-align:top;">{{ row.id }}</td>                     <td style="padding:8px;vertical-align:top;">{{ row.changed_at }}</td>                     <td style="padding:8px;vertical-align:top;">{{ row.username }}</td>                     <td style="padding:8px;vertical-align:top;">{{ row.action }}</td>                     <td style="padding:8px;vertical-align:top;">{{ row.table_name }}</td>                     <td style="padding:8px;vertical-align:top;">{{ row.row_id }}</td>                     <td style="padding:8px;vertical-align:top;max-width:320px;"><pre style="white-space:pre-wrap;margin:0;">{{ row.before_data }}</pre></td>                     <td style="padding:8px;vertical-align:top;max-width:320px;"><pre style="white-space:pre-wrap;margin:0;">{{ row.after_data }}</pre></td>                   </tr>                 {% empty %}                   <tr><td colspan="8" style="padding:8px;">No records found.</td></tr>                 {% endfor %}               </tbody>             </table>           </div>         {% endif %}       </div>       {% endblock %}       
       ```
       
       ---
       
       ## Файл: `templates\admin\backup_restore.html`
       
       ```html
       {% extends "admin/base_site.html" %}       {% load i18n %}              {% block content %}       <div id="content-main">         <h1>Backup and restore</h1>         <p>Operations work with current database state. Use only trusted JSON backup files for restore.</p>                <div class="module aligned" style="margin-bottom: 24px;">           <h2>Create backup</h2>           <form method="post">             {% csrf_token %}             <input type="hidden" name="action" value="backup">             <button type="submit" class="default">Download backup (JSON)</button>           </form>         </div>                <div class="module aligned">           <h2>Restore from backup</h2>           <form method="post" enctype="multipart/form-data">             {% csrf_token %}             <input type="hidden" name="action" value="restore">             {{ form.as_p }}             <p style="color:#b94a48;">               Warning: restore clears current data and loads state from selected backup file.             </p>             <button type="submit" class="default">Restore</button>           </form>         </div>       </div>       {% endblock %}       
       ```
       
       ---
       
       ## Файл: `templates\admin\base_site.html`
       
       ```html
       {% extends "admin/base.html" %}       {% load i18n static %}              {% block title %}{{ title }} | {{ site_title|default:_('Django site admin') }}{% endblock %}              {% block branding %}       <div id="site-name">         <a href="{% url 'admin:index' %}">{{ site_header|default:_('Django administration') }}</a>       </div>       {% if user.is_anonymous %}         {% include "admin/color_theme_toggle.html" %}       {% endif %}       {% endblock %}              {% block nav-global %}       {% if request.user.is_staff %}         <a href="{% url 'admin:audit_log' %}" style="margin-left: 16px; color: #fff;">           Audit log         </a>         <a href="{% url 'admin:backup_restore' %}" style="margin-left: 16px; color: #fff;">           Backup / Restore         </a>       {% endif %}       {% endblock %}       
       ```
       
       ---
       
       ## Файл: `tmp.py`
       
       ```py
       from pathlib import Path       path = Path('tokens/static/label/requests.js')       text = path.read_text(encoding='utf-8')       marker = "  async function loadLabelRequests() {\n    if (!requestsBody) { return; }\n    setMessage(requestsMessage, '??????? ????...');\n    try {\n      const data = await apiFetch('/api/label/requests/');\n      renderIssuerRequests(data.requests || []);\n      setMessage(requestsMessage, '');\n    } catch (err) {\n      setMessage(requestsMessage, err.message || '?? ????? ??????? ????', true);\n    }\n  }\n\n\n\n"       if marker not in text:           raise SystemExit('marker not found')       insert = "  function openIssuerRequestModal(req) {\n    currentIssuerRequest = req;\n    if (!requestModal) { return; }\n    if (requestToken) { requestToken.textContent = req.token_symbol or '-'; }\n    if (requestPrice) { requestPrice.textContent = formatMoney(req.price_per_unit); }\n    if (requestQty) { requestQty.textContent = formatNumber(req.quantity); }\n    if (requestStatus) { requestStatus.textContent = req.status_display or req.status or '-'; }\n    if (requestMessage) { setMessage(requestMessage, ''); }\n    if (requestMethodSelect) { requestMethodSelect.value = ''; }
           if (requestReferenceInput) { requestReferenceInput.value = ''; }           if (requestPaymentFields) {             requestPaymentFields.style.display = 'grid' if req.can_pay else 'none'           }           if (requestPayBtn) { requestPayBtn.disabled = not req.can_pay }           if (requestCancelBtn) { requestCancelBtn.disabled = not req.can_cancel }           openModal(requestModal)         }       
       
       ```
       
       ---
       
       ## Файл: `tokens\__init__.py`
       
       ```py
       ```
       
       ---
       
       ## Файл: `tokens\admin.py`
       
       ```py
       import os       import tempfile       from io import StringIO              from django import forms       from django.contrib import admin, messages       from django.contrib.admin.views.decorators import staff_member_required       from django.core import management       from django.db import connection, transaction       from django.http import HttpResponse       from django.shortcuts import redirect       from django.template.response import TemplateResponse       from django.urls import path       from django.utils import timezone              from .models import (           AnalyticsSnapshot,           Announcement,           DividendPayout,           DividendSchedule,           Holding,           Investor,           Issuer,           Label,           PriceHistory,           Token,           TokenCreationRequest,           TokenOrder,           Transaction,           UserPreference,           UserProfile,       )                     class AdminRestoreForm(forms.Form):           backup_file = forms.FileField(label="Backup file (.json)")                     @staff_member_required       def audit_log_view(request):           if not request.user.is_superuser:               messages.error(request, "Audit log is available only for superuser.")               return redirect("admin:index")                  username = (request.GET.get("username") or "").strip()           table_name = (request.GET.get("table_name") or "").strip()           action = (request.GET.get("action") or "").strip()           limit_raw = (request.GET.get("limit") or "200").strip()           try:               limit = max(10, min(int(limit_raw), 1000))           except ValueError:               limit = 200                  rows = []           error_text = ""           filters = []           params = []           if username:               filters.append("LOWER(username) LIKE LOWER(%s)")               params.append(f"%{username}%")           if table_name:               filters.append("LOWER(table_name) LIKE LOWER(%s)")               params.append(f"%{table_name}%")           if action:               filters.append("action = %s")               params.append(action)                  where_sql = f"WHERE {' AND '.join(filters)}" if filters else ""           sql = f"""               SELECT id, username, action, table_name, row_id, changed_at, before_data, after_data               FROM audit_log               {where_sql}               ORDER BY changed_at DESC               LIMIT %s           """           params.append(limit)                  try:               with connection.cursor() as cursor:                   cursor.execute(sql, params)                   for rec in cursor.fetchall():                       rows.append(                           {                               "id": rec[0],                               "username": rec[1] or "",                               "action": rec[2] or "",                               "table_name": rec[3] or "",                               "row_id": rec[4] or "",                               "changed_at": rec[5],                               "before_data": rec[6],                               "after_data": rec[7],                           }                       )           except Exception as exc:               error_text = str(exc)                  context = {               **admin.site.each_context(request),               "title": "Audit log",               "rows": rows,               "error_text": error_text,               "username_filter": username,               "table_filter": table_name,               "action_filter": action,               "limit_filter": limit,           }           return TemplateResponse(request, "admin/audit_log.html", context)                     @staff_member_required       def backup_restore_view(request):           if not request.user.is_superuser:               messages.error(request, "Restore is available only for superuser.")               return redirect("admin:index")                  form = AdminRestoreForm()           if request.method == "POST":               action = request.POST.get("action")                      if action == "backup":                   buffer = StringIO()                   management.call_command(                       "dumpdata",                       "--natural-foreign",                       "--natural-primary",                       "--indent",                       "2",                       stdout=buffer,                   )                   payload = buffer.getvalue()                   filename = f"backup_{timezone.now().strftime('%Y%m%d_%H%M%S')}.json"                   response = HttpResponse(payload, content_type="application/json; charset=utf-8")                   response["Content-Disposition"] = f'attachment; filename="{filename}"'                   return response                      if action == "restore":                   form = AdminRestoreForm(request.POST, request.FILES)                   if form.is_valid():                       uploaded = form.cleaned_data["backup_file"]                       if not uploaded.name.lower().endswith(".json"):                           messages.error(request, "Only JSON backups are supported.")                           return redirect("admin:backup_restore")                              tmp_path = None                       try:                           with tempfile.NamedTemporaryFile(delete=False, suffix=".json") as tmp:                               for chunk in uploaded.chunks():                                   tmp.write(chunk)                               tmp_path = tmp.name                                  with transaction.atomic():                               management.call_command("flush", interactive=False, verbosity=0)                               management.call_command("loaddata", tmp_path, verbosity=0)                                  messages.success(request, "Restore completed successfully.")                           return redirect("admin:backup_restore")                       except Exception as exc:                           messages.error(request, f"Restore error: {exc}")                       finally:                           if tmp_path and os.path.exists(tmp_path):                               os.remove(tmp_path)                   else:                       messages.error(request, "Select a valid backup file.")                  context = {               **admin.site.each_context(request),               "title": "Backup and restore",               "form": form,           }           return TemplateResponse(request, "admin/backup_restore.html", context)                     original_get_urls = admin.site.get_urls                     def get_admin_urls():           custom_urls = [               path(                   "maintenance/audit-log/",                   admin.site.admin_view(audit_log_view),                   name="audit_log",               ),               path(                   "maintenance/backup-restore/",                   admin.site.admin_view(backup_restore_view),                   name="backup_restore",               ),           ]           return custom_urls + original_get_urls()                     admin.site.get_urls = get_admin_urls                     @admin.register(Issuer)       class IssuerAdmin(admin.ModelAdmin):           list_display = ("name", "cash_balance")                     @admin.register(Token)       class TokenAdmin(admin.ModelAdmin):           list_display = ("name", "symbol", "issuer", "total_minted", "max_supply", "price", "is_active", "created_at")           list_filter = ("is_active", "issuer")                     @admin.register(Label)       class LabelAdmin(admin.ModelAdmin):           list_display = ("name", "primary_token", "cash_balance", "sales_limit", "popularity_score", "profitability_score")                     @admin.register(Investor)       class InvestorAdmin(admin.ModelAdmin):           list_display = ("name", "cash_balance")                     @admin.register(Holding)       class HoldingAdmin(admin.ModelAdmin):           list_display = ("token", "label", "investor", "quantity")                     @admin.register(Transaction)       class TransactionAdmin(admin.ModelAdmin):           list_display = ("tx_type", "token", "quantity", "price_per_unit", "created_at")                     @admin.register(PriceHistory)       class PriceHistoryAdmin(admin.ModelAdmin):           list_display = ("token", "price", "created_at")                     @admin.register(UserProfile)       class UserProfileAdmin(admin.ModelAdmin):           list_display = ("user", "role", "issuer", "label", "investor")           raw_id_fields = ("user", "issuer", "label", "investor")                     @admin.register(UserPreference)       class UserPreferenceAdmin(admin.ModelAdmin):           list_display = ("user", "theme", "date_format", "time_format", "page_size", "default_currency")           raw_id_fields = ("user",)                     @admin.register(TokenOrder)       class TokenOrderAdmin(admin.ModelAdmin):           list_display = (               "id",               "token",               "order_type",               "status",               "quantity",               "price_per_unit",               "reserved_amount",               "created_at",           )           list_filter = ("status", "order_type")           raw_id_fields = ("token", "issuer", "label", "investor", "created_by")                     @admin.register(DividendSchedule)       class DividendScheduleAdmin(admin.ModelAdmin):           list_display = ("token", "percentage", "scheduled_for", "status", "created_by")           list_filter = ("status",)           raw_id_fields = ("token", "created_by")                     @admin.register(DividendPayout)       class DividendPayoutAdmin(admin.ModelAdmin):           list_display = ("schedule", "investor", "payout_amount", "status", "created_at")           list_filter = ("status",)           raw_id_fields = ("schedule", "investor")                     @admin.register(AnalyticsSnapshot)       class AnalyticsSnapshotAdmin(admin.ModelAdmin):           list_display = ("token", "as_of", "total_labels", "total_investors", "average_price")           raw_id_fields = ("token",)                     @admin.register(Announcement)       class AnnouncementAdmin(admin.ModelAdmin):           list_display = ("title", "issuer", "audience", "created_at")           raw_id_fields = ("issuer",)                     @admin.register(TokenCreationRequest)       class TokenCreationRequestAdmin(admin.ModelAdmin):           list_display = ("token_name", "symbol", "issuer", "label", "status", "created_at")           list_filter = ("status",)           raw_id_fields = ("issuer", "label")       
       ```
       
       ---
       
       ## Файл: `tokens\apps.py`
       
       ```py
       from django.apps import AppConfig                     class TokensConfig(AppConfig):           default_auto_field = 'django.db.models.BigAutoField'           name = 'tokens'                  def ready(self):               from . import signals  # noqa: F401       
       ```
       
       ---
       
       ## Файл: `tokens\audit_context.py`
       
       ```py
       import threading                     _local = threading.local()                     def set_current_username(username: str) -> None:           _local.username = username                     def get_current_username() -> str:           return getattr(_local, "username", "anonymous")                     def clear_current_username() -> None:           if hasattr(_local, "username"):               delattr(_local, "username")       
       ```
       
       ---
       
       ## Файл: `tokens\exceptions.py`
       
       ```py
       from rest_framework.views import exception_handler                     def custom_exception_handler(exc, context):           response = exception_handler(exc, context)           if response is None:               return response                  status_code = response.status_code           default_code = f"HTTP_{status_code}"                  if isinstance(response.data, dict):               if "code" not in response.data:                   response.data["code"] = default_code               if "detail" not in response.data and "message" in response.data:                   response.data["detail"] = response.data["message"]           else:               response.data = {                   "detail": str(response.data),                   "code": default_code,               }                  return response       
       ```
       
       ---
       
       ## Файл: `tokens\management\commands\run_dividend_schedule.py`
       
       ```py
       from django.core.management.base import BaseCommand, CommandError       from tokens.models import DividendSchedule                     class Command(BaseCommand):
           help = "Запускает начисление по расписанию дивидендов (использует хранимую процедуру в Postgres при наличии)"
                  def add_arguments(self, parser):
               parser.add_argument('schedule_id', type=int, help='ID записи DividendSchedule')                  def handle(self, *args, **options):               schedule_id = options['schedule_id']               try:                   schedule = DividendSchedule.objects.get(pk=schedule_id)               except DividendSchedule.DoesNotExist as exc:                   raise CommandError(f'DividendSchedule {schedule_id} not found') from exc                      schedule.execute_schedule()               self.stdout.write(self.style.SUCCESS(f'Dividends for schedule {schedule_id} processed (status={schedule.status})'))       
       ```
       
       ---
       
       ## Файл: `tokens\management\commands\seed_demo.py`
       
       ```py
       from django.core.management.base import BaseCommand
       from decimal import Decimal
       
       class Command(BaseCommand):
           help = 'Seed demo data for tokens app'
       
           def handle(self, *args, **options):
               from tokens.models import Issuer, Token, Label, Investor
       
               self.stdout.write('Seeding demo data...')
               issuer, _ = Issuer.objects.get_or_create(name='Acme Corp', defaults={'cash_balance': Decimal('100000.00')})
               label, _ = Label.objects.get_or_create(name='Main Label', defaults={'cash_balance': Decimal('50000.00')})
               investor1, _ = Investor.objects.get_or_create(name='Ivan Investor', defaults={'cash_balance': Decimal('10000.00')})
               investor2, _ = Investor.objects.get_or_create(name='Olga Investor', defaults={'cash_balance': Decimal('15000.00')})
       
               t1, _ = Token.objects.get_or_create(issuer=issuer, symbol='ACM', defaults={'name': 'Acme Token', 'price': Decimal('1.50'), 'max_supply': Decimal('1000000')})
               t2, _ = Token.objects.get_or_create(issuer=issuer, symbol='ACM-P', defaults={'name': 'Acme Preferred', 'price': Decimal('10.00'), 'max_supply': Decimal('500000')})
       
               # Issue some tokens to label via Issuer.sell_to_label
               try:
                   issuer.sell_to_label(t1, label, quantity='1000', price_per_unit='1.00')
               except Exception as e:
                   self.stderr.write('Issue t1: %s' % e)
               try:
                   issuer.sell_to_label(t2, label, quantity='200', price_per_unit='8.00')
               except Exception as e:
                   self.stderr.write('Issue t2: %s' % e)
       
               # Label sells to investors
               try:
                   label.sell_to_investor(t1, investor1, quantity='100', price_per_unit='1.20')
               except Exception as e:
                   self.stderr.write('Label->Investor1: %s' % e)
               try:
                   label.sell_to_investor(t2, investor2, quantity='20', price_per_unit='9.00')
               except Exception as e:
                   self.stderr.write('Label->Investor2: %s' % e)
       
               self.stdout.write('Seed complete.')
       
       ```
       
       ---
       
       ## Файл: `tokens\management\commands\simulate_index_data.py`
       
       ```py
       from decimal import Decimal              from django.contrib.auth.models import User       from django.core.management.base import BaseCommand       from django.utils import timezone                     class Command(BaseCommand):           help = 'Generate deterministic market activity to populate index charts'                  def handle(self, *args, **options):               from tokens.models import (                   Holding,                   Investor,                   Issuer,                   Label,                   Token,                   TokenOrder,                   Transaction,                   UserProfile,               )                      self.stdout.write(self.style.MIGRATE_HEADING('Creating simulated market data'))               now = timezone.now()                      issuer, _ = Issuer.objects.get_or_create(                   name='Demo Emitter',                   defaults={'cash_balance': Decimal('500000.00')},               )                      token, _ = Token.objects.get_or_create(                   issuer=issuer,                   symbol='DEM',                   defaults={                       'name': 'Demo Music Token',                       'price': Decimal('10.00'),                       'max_supply': Decimal('1000000'),                   },               )               token.price = Decimal('10.00')               token.total_minted = Decimal('0')               token.save(update_fields=['price', 'total_minted'])                      labels = []               for name in ['Nebula Music', 'Aurora Sounds', 'Pulse Records']:                   label, _ = Label.objects.get_or_create(                       name=name,                       defaults={'cash_balance': Decimal('150000.00'), 'sales_limit': Decimal('250000.00')},                   )                   label.cash_balance = Decimal('150000.00')                   label.save(update_fields=['cash_balance'])                   labels.append(label)                      investors = []               for name in ['Ivan Investor', 'Mia Collector', 'Liam Trader']:                   investor, _ = Investor.objects.get_or_create(                       name=name,                       defaults={'cash_balance': Decimal('80000.00')},                   )                   investor.cash_balance = Decimal('80000.00')                   investor.save(update_fields=['cash_balance'])                   investors.append(investor)                      def ensure_profile(username, role, issuer_obj=None, label_obj=None, investor_obj=None):                   user, created = User.objects.get_or_create(                       username=username,                       defaults={'email': f'{username}@example.com'},                   )                   if created:                       user.set_password('demo12345')                       user.save()                   profile, _ = UserProfile.objects.get_or_create(user=user, defaults={'role': role})                   profile.role = role                   profile.issuer = issuer_obj                   profile.label = label_obj                   profile.investor = investor_obj                   profile.save()                   return user                      issuer_user = ensure_profile('demo_issuer', UserProfile.ROLE_ISSUER, issuer_obj=issuer)               for idx, label in enumerate(labels, start=1):                   ensure_profile(f'label_{idx}', UserProfile.ROLE_LABEL, label_obj=label)               for idx, investor in enumerate(investors, start=1):                   ensure_profile(f'investor_{idx}', UserProfile.ROLE_INVESTOR, investor_obj=investor)                      Holding.objects.filter(token=token).delete()               Transaction.objects.filter(token=token).delete()               TokenOrder.objects.filter(token=token).delete()                      issuer.cash_balance = Decimal('500000.00')               issuer.save(update_fields=['cash_balance'])                      issue_scenarios = [                   {'label': labels[0], 'hours': 96, 'quantity': Decimal('1500'), 'price': Decimal('9.5')},                   {'label': labels[1], 'hours': 72, 'quantity': Decimal('2000'), 'price': Decimal('10.0')},                   {'label': labels[2], 'hours': 48, 'quantity': Decimal('1800'), 'price': Decimal('11.2')},                   {'label': labels[0], 'hours': 36, 'quantity': Decimal('1200'), 'price': Decimal('11.0')},                   {'label': labels[1], 'hours': 24, 'quantity': Decimal('1000'), 'price': Decimal('12.4')},                   {'label': labels[2], 'hours': 12, 'quantity': Decimal('900'), 'price': Decimal('13.2')},               ]                      for entry in issue_scenarios:                   timestamp = now - timezone.timedelta(hours=entry['hours'])                   issuer.sell_to_label(token, entry['label'], quantity=entry['quantity'], price_per_unit=entry['price'])                   tx = Transaction.objects.filter(token=token, tx_type=Transaction.TYPE_ISSUE).order_by('-id').first()                   Transaction.objects.filter(pk=tx.pk).update(created_at=timestamp)                   order = TokenOrder.objects.create(                       token=token,                       issuer=issuer,                       label=entry['label'],                       order_type=TokenOrder.TYPE_LABEL_PURCHASE,                       status=TokenOrder.STATUS_FILLED,                       quantity=entry['quantity'],                       price_per_unit=entry['price'],                       created_by=issuer_user,                       processed_at=timestamp,                   )                   TokenOrder.objects.filter(pk=order.pk).update(created_at=timestamp, processed_at=timestamp)                      sale_scenarios = [                   {'label': labels[0], 'investor': investors[0], 'hours': 90, 'quantity': Decimal('200'), 'price': Decimal('10.2')},                   {'label': labels[1], 'investor': investors[1], 'hours': 60, 'quantity': Decimal('300'), 'price': Decimal('11.8')},                   {'label': labels[2], 'investor': investors[2], 'hours': 30, 'quantity': Decimal('180'), 'price': Decimal('12.9')},                   {'label': labels[0], 'investor': investors[1], 'hours': 18, 'quantity': Decimal('160'), 'price': Decimal('13.5')},                   {'label': labels[1], 'investor': investors[2], 'hours': 8, 'quantity': Decimal('140'), 'price': Decimal('14.1')},               ]                      for entry in sale_scenarios:                   timestamp = now - timezone.timedelta(hours=entry['hours'])                   entry['label'].sell_to_investor(token, entry['investor'], quantity=entry['quantity'], price_per_unit=entry['price'])                   tx = Transaction.objects.filter(token=token, tx_type=Transaction.TYPE_LABEL_TO_INVESTOR).order_by('-id').first()                   if tx:                       Transaction.objects.filter(pk=tx.pk).update(created_at=timestamp)                      self.stdout.write(self.style.SUCCESS('Demo market history ready. Login demo_issuer / demo12345'))       
       ```
       
       ---
       
       ## Файл: `tokens\middleware.py`
       
       ```py
       from django.db import connection       from .audit_context import set_current_username, clear_current_username                     class AuditUserContextMiddleware:           """Attach current username to PostgreSQL session for audit triggers."""                  def __init__(self, get_response):               self.get_response = get_response                  def __call__(self, request):               user = getattr(request, "user", None)               username = getattr(user, "username", None) if getattr(user, "is_authenticated", False) else "anonymous"               set_current_username(username)               if connection.vendor == "postgresql":                   with connection.cursor() as cursor:                       cursor.execute("SELECT set_config('app.current_user', %s, false)", [username])               try:                   return self.get_response(request)               finally:                   clear_current_username()       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\__init__.py`
       
       ```py
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0001_initial.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-10 11:34
       
       import django.db.models.deletion
       from decimal import Decimal
       from django.conf import settings
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           initial = True
       
           dependencies = [
               migrations.swappable_dependency(settings.AUTH_USER_MODEL),
           ]
       
           operations = [
               migrations.CreateModel(
                   name='Investor',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('name', models.CharField(max_length=200)),
                       ('cash_balance', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=20)),
                   ],
               ),
               migrations.CreateModel(
                   name='Issuer',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('name', models.CharField(max_length=200)),
                       ('cash_balance', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=20)),
                   ],
               ),
               migrations.CreateModel(
                   name='Label',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('name', models.CharField(max_length=200)),
                       ('cash_balance', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=20)),
                   ],
               ),
               migrations.CreateModel(
                   name='Token',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('name', models.CharField(max_length=200)),
                       ('symbol', models.CharField(max_length=20)),
                       ('max_supply', models.DecimalField(blank=True, decimal_places=8, max_digits=30, null=True)),
                       ('total_minted', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),
                       ('price', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=20)),
                       ('issuer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='tokens', to='tokens.issuer')),
                   ],
               ),
               migrations.CreateModel(
                   name='PriceHistory',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('price', models.DecimalField(decimal_places=8, max_digits=20)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='price_history', to='tokens.token')),
                   ],
               ),
               migrations.CreateModel(
                   name='Transaction',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('tx_type', models.CharField(choices=[('ISSUE', 'Issue'), ('LABEL_TO_INVESTOR', 'Label to Investor')], max_length=40)),
                       ('quantity', models.DecimalField(decimal_places=8, max_digits=30)),
                       ('price_per_unit', models.DecimalField(decimal_places=8, max_digits=20)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('from_name', models.CharField(blank=True, max_length=200, null=True)),
                       ('to_name', models.CharField(blank=True, max_length=200, null=True)),
                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='tokens.token')),
                   ],
               ),
               migrations.CreateModel(
                   name='UserProfile',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('role', models.CharField(choices=[('issuer', 'Issuer'), ('label', 'Label'), ('investor', 'Investor')], max_length=20)),
                       ('investor', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='tokens.investor')),
                       ('issuer', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='tokens.issuer')),
                       ('label', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='tokens.label')),
                       ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='userprofile', to=settings.AUTH_USER_MODEL)),
                   ],
               ),
               migrations.CreateModel(
                   name='Holding',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('quantity', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),
                       ('investor', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='tokens.investor')),
                       ('label', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.CASCADE, to='tokens.label')),
                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='tokens.token')),
                   ],
                   options={
                       'unique_together': {('token', 'investor'), ('token', 'label')},
                   },
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0002_audit.py`
       
       ```py
       """Create audit table and triggers for key tables.
       
       This migration contains raw PostgreSQL DDL (functions/triggers) and will be
       executed only when the database backend is PostgreSQL. For SQLite (local
       development without Postgres) the migration is a no-op.
       """
       from pathlib import Path
       from django.db import migrations
       
       
       def _get_sql_text():
           # locate sql file relative to project root
           sql_path = Path(__file__).resolve().parents[2] / 'sql' / 'audit_function_and_triggers.sql'
           return sql_path.read_text(encoding='utf-8')
       
       
       def apply_audit(apps, schema_editor):
           # only apply on Postgres
           if schema_editor.connection.vendor != 'postgresql':
               return
           sql = _get_sql_text()
           with schema_editor.connection.cursor() as cursor:
               cursor.execute(sql)
       
       
       def unapply_audit(apps, schema_editor):
           if schema_editor.connection.vendor != 'postgresql':
               return
           reverse_sql = """
           DO $$
           BEGIN
             IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_pricehistory') THEN
               EXECUTE 'DROP TRIGGER trg_audit_tokens_pricehistory ON tokens_pricehistory';
             END IF;
             IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_transaction') THEN
               EXECUTE 'DROP TRIGGER trg_audit_tokens_transaction ON tokens_transaction';
             END IF;
             IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_holding') THEN
               EXECUTE 'DROP TRIGGER trg_audit_tokens_holding ON tokens_holding';
             END IF;
             IF EXISTS (SELECT 1 FROM pg_trigger WHERE tgname = 'trg_audit_tokens_token') THEN
               EXECUTE 'DROP TRIGGER trg_audit_tokens_token ON tokens_token';
             END IF;
             DROP FUNCTION IF EXISTS audit_if_changed();
             DROP TABLE IF EXISTS audit_log;
           END;
           $$;
           """
           with schema_editor.connection.cursor() as cursor:
               cursor.execute(reverse_sql)
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0001_initial'),
           ]
       
           operations = [
               migrations.RunPython(apply_audit, unapply_audit),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0003_dividendschedule_userpreference_analyticssnapshot_and_more.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-11 11:56
       
       import django.core.validators
       import django.db.models.deletion
       from decimal import Decimal
       from django.conf import settings
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0002_audit'),
               migrations.swappable_dependency(settings.AUTH_USER_MODEL),
           ]
       
           operations = [
               migrations.CreateModel(
                   name='DividendSchedule',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('percentage', models.DecimalField(decimal_places=2, max_digits=5, validators=[django.core.validators.MinValueValidator(Decimal('0.01')), django.core.validators.MaxValueValidator(Decimal('100'))])),
                       ('scheduled_for', models.DateTimeField()),
                       ('description', models.CharField(blank=True, max_length=255)),
                       ('status', models.CharField(choices=[('PLANNED', 'Planned'), ('EXECUTED', 'Executed'), ('CANCELLED', 'Cancelled')], default='PLANNED', max_length=20)),
                       ('executed_at', models.DateTimeField(blank=True, null=True)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_dividend_schedules', to=settings.AUTH_USER_MODEL)),
                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dividend_schedules', to='tokens.token')),
                   ],
               ),
               migrations.CreateModel(
                   name='UserPreference',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('theme', models.CharField(default='light', max_length=20)),
                       ('date_format', models.CharField(choices=[('DD.MM.YYYY', 'DD.MM.YYYY'), ('YYYY-MM-DD', 'YYYY-MM-DD')], default='DD.MM.YYYY', max_length=20)),
                       ('number_format', models.CharField(default='1 234,56', max_length=20)),
                       ('page_size', models.PositiveIntegerField(default=20, validators=[django.core.validators.MinValueValidator(5), django.core.validators.MaxValueValidator(200)])),
                       ('default_currency', models.CharField(default='USD', max_length=10)),
                       ('hotkeys', models.JSONField(blank=True, default=dict)),
                       ('saved_filters', models.JSONField(blank=True, default=dict)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('updated_at', models.DateTimeField(auto_now=True)),
                       ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='preferences', to=settings.AUTH_USER_MODEL)),
                   ],
               ),
               migrations.CreateModel(
                   name='AnalyticsSnapshot',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('as_of', models.DateTimeField()),
                       ('total_labels', models.PositiveIntegerField(default=0)),
                       ('total_investors', models.PositiveIntegerField(default=0)),
                       ('label_inventory', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),
                       ('investor_inventory', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),
                       ('average_price', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=20)),
                       ('notes', models.CharField(blank=True, max_length=255)),
                       ('payload', models.JSONField(blank=True, default=dict)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='analytics_snapshots', to='tokens.token')),
                   ],
                   options={
                       'indexes': [models.Index(fields=['as_of'], name='tokens_anal_as_of_02ccd7_idx')],
                       'unique_together': {('token', 'as_of')},
                   },
               ),
               migrations.CreateModel(
                   name='DividendPayout',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('holding_quantity', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),
                       ('payout_amount', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=20)),
                       ('status', models.CharField(choices=[('PENDING', 'Pending'), ('PAID', 'Paid'), ('FAILED', 'Failed')], default='PENDING', max_length=20)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('paid_at', models.DateTimeField(blank=True, null=True)),
                       ('investor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='dividend_payouts', to='tokens.investor')),
                       ('schedule', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='payouts', to='tokens.dividendschedule')),
                   ],
                   options={
                       'unique_together': {('schedule', 'investor')},
                   },
               ),
               migrations.CreateModel(
                   name='TokenOrder',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('order_type', models.CharField(choices=[('LABEL_PURCHASE', 'Label purchase from issuer'), ('INVESTOR_PURCHASE', 'Investor purchase from label'), ('INVESTOR_SELL', 'Investor sell back to label')], max_length=32)),
                       ('status', models.CharField(choices=[('NEW', 'New'), ('APPROVED', 'Approved'), ('REJECTED', 'Rejected'), ('FILLED', 'Filled')], default='NEW', max_length=20)),
                       ('quantity', models.DecimalField(decimal_places=8, max_digits=30, validators=[django.core.validators.MinValueValidator(Decimal('1E-8'))])),
                       ('price_per_unit', models.DecimalField(decimal_places=8, max_digits=20, validators=[django.core.validators.MinValueValidator(Decimal('1E-8'))])),
                       ('notes', models.TextField(blank=True)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('processed_at', models.DateTimeField(blank=True, null=True)),
                       ('created_by', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='created_orders', to=settings.AUTH_USER_MODEL)),
                       ('investor', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='orders', to='tokens.investor')),
                       ('issuer', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='orders', to='tokens.issuer')),
                       ('label', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='orders', to='tokens.label')),
                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='orders', to='tokens.token')),
                   ],
                   options={
                       'indexes': [models.Index(fields=['token', 'order_type'], name='tokens_toke_token_i_0b17dd_idx'), models.Index(fields=['status'], name='tokens_toke_status_84a16c_idx')],
                   },
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0003_market_models.py`
       
       ```py
       from decimal import Decimal       from django.db import migrations, models       import django.db.models.deletion                     class Migration(migrations.Migration):                  dependencies = [               ('tokens', '0002_audit'),           ]                  operations = [               migrations.AddField(                   model_name='token',                   name='base_price',                   field=models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=20),               ),               migrations.CreateModel(                   name='DealEmitterLabel',                   fields=[                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),                       ('amount', models.DecimalField(decimal_places=8, max_digits=30)),                       ('price_per_token', models.DecimalField(decimal_places=8, max_digits=20)),                       ('created_at', models.DateTimeField(auto_now_add=True)),                       ('emitter', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_labels', to='tokens.issuer')),                       ('label', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_emitters', to='tokens.label')),                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_emitter_label', to='tokens.token')),                   ],               ),               migrations.CreateModel(                   name='DealLabelInvestor',                   fields=[                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),                       ('amount', models.DecimalField(decimal_places=8, max_digits=30)),                       ('price_per_token', models.DecimalField(decimal_places=8, max_digits=20)),                       ('created_at', models.DateTimeField(auto_now_add=True)),                       ('investor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_labels', to='tokens.investor')),                       ('label', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_with_investors', to='tokens.label')),                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='deals_label_investor', to='tokens.token')),                   ],               ),               migrations.CreateModel(                   name='Emission',                   fields=[                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),                       ('amount', models.DecimalField(decimal_places=8, max_digits=30)),                       ('price_per_token', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=20)),                       ('comment', models.CharField(blank=True, max_length=255)),                       ('created_at', models.DateTimeField(auto_now_add=True)),                       ('issuer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='emissions', to='tokens.issuer')),                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='emissions', to='tokens.token')),                   ],               ),               migrations.CreateModel(                   name='Payout',                   fields=[                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),                       ('amount', models.DecimalField(decimal_places=8, max_digits=20)),                       ('percent', models.DecimalField(decimal_places=2, max_digits=5)),                       ('payout_sum', models.DecimalField(decimal_places=2, max_digits=20)),                       ('created_at', models.DateTimeField(auto_now_add=True)),                       ('investor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='payouts', to='tokens.investor')),                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='payouts', to='tokens.token')),                   ],               ),               migrations.CreateModel(                   name='InvestorBalance',                   fields=[                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),                       ('amount', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),                       ('invested_sum', models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=20)),                       ('updated_at', models.DateTimeField(auto_now=True)),                       ('investor', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='balances', to='tokens.investor')),                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='investor_balances', to='tokens.token')),                   ],                   options={                       'unique_together': {('investor', 'token')},                   },               ),               migrations.CreateModel(                   name='LabelBalance',                   fields=[                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),                       ('amount', models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30)),                       ('updated_at', models.DateTimeField(auto_now=True)),                       ('label', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='balances', to='tokens.label')),                       ('token', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='label_balances', to='tokens.token')),                   ],                   options={                       'unique_together': {('label', 'token')},                   },               ),           ]       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0004_business_sql.py`
       
       ```py
       from pathlib import Path       from django.db import migrations                     def _read_sql():           sql_path = Path(__file__).resolve().parents[2] / 'sql' / 'business_operations.sql'           return sql_path.read_text(encoding='utf-8')                     def apply_sql(apps, schema_editor):           if schema_editor.connection.vendor != 'postgresql':               return           sql = _read_sql()           with schema_editor.connection.cursor() as cursor:               cursor.execute(sql)                     def unapply_sql(apps, schema_editor):           if schema_editor.connection.vendor != 'postgresql':               return           reverse_sql = """           DROP VIEW IF EXISTS investor_dividend_view;           DROP VIEW IF EXISTS token_performance_view;           DROP FUNCTION IF EXISTS sp_run_dividend_schedule(bigint);           DROP FUNCTION IF EXISTS sp_label_sell_tokens(bigint, bigint, bigint, numeric, numeric);           DROP FUNCTION IF EXISTS sp_issue_tokens(bigint, bigint, bigint, numeric, numeric);           """           with schema_editor.connection.cursor() as cursor:               cursor.execute(reverse_sql)                     class Migration(migrations.Migration):                  dependencies = [               ('tokens', '0003_dividendschedule_userpreference_analyticssnapshot_and_more'),           ]                  operations = [               migrations.RunPython(apply_sql, unapply_sql),           ]       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0005_label_avatar_url_label_popularity_score_and_more.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-11 15:19
       
       from decimal import Decimal
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0004_business_sql'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='label',
                   name='avatar_url',
                   field=models.URLField(blank=True),
               ),
               migrations.AddField(
                   model_name='label',
                   name='popularity_score',
                   field=models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=10),
               ),
               migrations.AddField(
                   model_name='label',
                   name='profitability_score',
                   field=models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=10),
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0006_token_created_at_token_description_token_is_active_and_more.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-11 16:45
       
       import django.db.models.deletion
       import django.utils.timezone
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0005_label_avatar_url_label_popularity_score_and_more'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='token',
                   name='created_at',
                   field=models.DateTimeField(default=django.utils.timezone.now),
               ),
               migrations.AddField(
                   model_name='token',
                   name='description',
                   field=models.TextField(blank=True),
               ),
               migrations.AddField(
                   model_name='token',
                   name='is_active',
                   field=models.BooleanField(default=True),
               ),
               migrations.CreateModel(
                   name='Announcement',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('title', models.CharField(max_length=200)),
                       ('message', models.TextField()),
                       ('audience', models.CharField(choices=[('all', 'Все'), ('label', 'Лейблы'), ('investor', 'Инвесторы')], default='all', max_length=20)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('issuer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='announcements', to='tokens.issuer')),
                   ],
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0007_tokencreationrequest.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-11 20:40
       
       import django.db.models.deletion
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0006_token_created_at_token_description_token_is_active_and_more'),
           ]
       
           operations = [
               migrations.CreateModel(
                   name='TokenCreationRequest',
                   fields=[
                       ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                       ('token_name', models.CharField(max_length=200)),
                       ('symbol', models.CharField(max_length=20)),
                       ('quantity', models.DecimalField(decimal_places=8, max_digits=30)),
                       ('price', models.DecimalField(decimal_places=8, max_digits=20)),
                       ('description', models.TextField(blank=True)),
                       ('status', models.CharField(choices=[('NEW', 'Новый'), ('APPROVED', 'Одобрен'), ('REJECTED', 'Отклонён'), ('FULFILLED', 'Выпущен')], default='NEW', max_length=20)),
                       ('created_at', models.DateTimeField(auto_now_add=True)),
                       ('issuer', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='token_requests', to='tokens.issuer')),
                       ('label', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='token_requests', to='tokens.label')),
                   ],
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0008_label_sales_limit.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-11 21:05
       
       from decimal import Decimal
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0007_tokencreationrequest'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='label',
                   name='sales_limit',
                   field=models.DecimalField(decimal_places=2, default=Decimal('0.00'), max_digits=20),
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0009_merge_0003_market_models_0008_label_sales_limit.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-15 22:19
       
       from django.db import migrations
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0003_market_models'),
               ('tokens', '0008_label_sales_limit'),
           ]
       
           operations = [
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0010_label_created_at_label_updated_at_and_more.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-17 11:29
       
       import django.utils.timezone
       from decimal import Decimal
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0009_merge_0003_market_models_0008_label_sales_limit'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='label',
                   name='created_at',
                   field=models.DateTimeField(default=django.utils.timezone.now, editable=False),
               ),
               migrations.AddField(
                   model_name='label',
                   name='updated_at',
                   field=models.DateTimeField(auto_now=True),
               ),
               migrations.AddField(
                   model_name='tokenorder',
                   name='investment_amount',
                   field=models.DecimalField(blank=True, decimal_places=2, max_digits=20, null=True),
               ),
               migrations.AddField(
                   model_name='tokenorder',
                   name='investment_term_days',
                   field=models.PositiveIntegerField(blank=True, null=True),
               ),
               migrations.AddField(
                   model_name='tokenorder',
                   name='reserved_amount',
                   field=models.DecimalField(decimal_places=8, default=Decimal('0'), max_digits=30),
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0011_tokenorder_paid_at_tokenorder_payment_method_and_more.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-20 10:56
       
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0010_label_created_at_label_updated_at_and_more'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='tokenorder',
                   name='paid_at',
                   field=models.DateTimeField(blank=True, null=True),
               ),
               migrations.AddField(
                   model_name='tokenorder',
                   name='payment_method',
                   field=models.CharField(blank=True, choices=[('sbp', 'СБП'), ('card', 'Банковская карта'), ('other', 'Другие')], max_length=16),
               ),
               migrations.AddField(
                   model_name='tokenorder',
                   name='payment_reference',
                   field=models.CharField(blank=True, max_length=255),
               ),
               migrations.AlterField(
                   model_name='tokenorder',
                   name='status',
                   field=models.CharField(choices=[('NEW', 'New'), ('APPROVED', 'Approved'), ('WAIT_PAYMENT', 'Waiting payment'), ('REJECTED', 'Rejected'), ('FILLED', 'Filled')], default='NEW', max_length=20),
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0012_label_primary_token.py`
       
       ```py
       # Generated by Django 5.2.8 on 2025-11-23 22:48
       
       import django.db.models.deletion
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0011_tokenorder_paid_at_tokenorder_payment_method_and_more'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='label',
                   name='primary_token',
                   field=models.ForeignKey(blank=True, help_text='Основной токен, с которым работает лейбл', null=True, on_delete=django.db.models.deletion.PROTECT, related_name='assigned_labels', to='tokens.token'),
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0013_single_issuer.py`
       
       ```py
       from django.db import migrations              def enforce_single_issuer(apps, schema_editor):           Issuer = apps.get_model('tokens', 'Issuer')           Token = apps.get_model('tokens', 'Token')           Emission = apps.get_model('tokens', 'Emission')           DealEmitterLabel = apps.get_model('tokens', 'DealEmitterLabel')           UserProfile = apps.get_model('tokens', 'UserProfile')           TokenOrder = apps.get_model('tokens', 'TokenOrder')           Announcement = apps.get_model('tokens', 'Announcement')           TokenCreationRequest = apps.get_model('tokens', 'TokenCreationRequest')                  issuers = Issuer.objects.order_by('id')           if not issuers.exists():               Issuer.objects.create(name='Primary Issuer')               return                  primary = issuers.first()           for issuer in issuers.exclude(pk=primary.pk):               Token.objects.filter(issuer=issuer).update(issuer=primary)               Emission.objects.filter(issuer=issuer).update(issuer=primary)               DealEmitterLabel.objects.filter(emitter=issuer).update(emitter=primary)               UserProfile.objects.filter(issuer=issuer).update(issuer=primary)               TokenOrder.objects.filter(issuer=issuer).update(issuer=primary)               Announcement.objects.filter(issuer=issuer).update(issuer=primary)               TokenCreationRequest.objects.filter(issuer=issuer).update(issuer=primary)           Issuer.objects.exclude(pk=primary.pk).delete()                     class Migration(migrations.Migration):                  dependencies = [               ('tokens', '0012_label_primary_token'),           ]                  operations = [               migrations.RunPython(enforce_single_issuer, migrations.RunPython.noop),           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0014_label_token_display_name.py`
       
       ```py
       # Generated by Django 5.2.2 on 2026-02-12 18:11
       
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0013_single_issuer'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='label',
                   name='token_display_name',
                   field=models.CharField(blank=True, help_text='Имя токена, отображаемое инвестору', max_length=200),
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0015_sqlite_audit_table.py`
       
       ```py
       from django.db import migrations                     def create_audit_table_for_non_postgres(apps, schema_editor):           if schema_editor.connection.vendor == "postgresql":               return           schema_editor.execute(               """               CREATE TABLE IF NOT EXISTS audit_log (                 id INTEGER PRIMARY KEY AUTOINCREMENT,                 username TEXT,                 action TEXT,                 table_name TEXT,                 row_id TEXT,                 changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,                 before_data TEXT,                 after_data TEXT               );               """           )                     def drop_audit_table_for_non_postgres(apps, schema_editor):           if schema_editor.connection.vendor == "postgresql":               return           schema_editor.execute("DROP TABLE IF EXISTS audit_log;")                     class Migration(migrations.Migration):           dependencies = [               ("tokens", "0014_label_token_display_name"),           ]                  operations = [               migrations.RunPython(                   create_audit_table_for_non_postgres,                   drop_audit_table_for_non_postgres,               ),           ]       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0016_userpreference_time_format.py`
       
       ```py
       from django.db import migrations, models                     class Migration(migrations.Migration):                  dependencies = [               ("tokens", "0015_sqlite_audit_table"),           ]                  operations = [               migrations.AddField(                   model_name="userpreference",                   name="time_format",                   field=models.CharField(                       choices=[("24h", "24-hour (23:59)"), ("12h", "12-hour (11:59 PM)")],                       default="24h",                       max_length=10,                   ),               ),           ]       
       ```
       
       ---
       
       ## Файл: `tokens\migrations\0017_userpreference_telegram_chat_id.py`
       
       ```py
       # Generated by Django 5.2.2 on 2026-02-12 22:27
       
       from django.db import migrations, models
       
       
       class Migration(migrations.Migration):
       
           dependencies = [
               ('tokens', '0016_userpreference_time_format'),
           ]
       
           operations = [
               migrations.AddField(
                   model_name='userpreference',
                   name='telegram_chat_id',
                   field=models.CharField(blank=True, default='', max_length=32),
               ),
           ]
       
       ```
       
       ---
       
       ## Файл: `tokens\models.py`
       
       ```py
       from django.db import connection, models, transaction
       from django.contrib.auth.models import User
       from decimal import Decimal
       from django.utils import timezone
       from django.core.validators import MinValueValidator, MaxValueValidator
       from django.utils import timezone
       
       
       def _use_postgres_routines():
           return connection.vendor == 'postgresql'
       
       
       def _call_issue_tokens_sp(issuer_id, token_id, label_id, quantity, price_per_unit):
           with connection.cursor() as cursor:
               cursor.execute(
                   "SELECT sp_issue_tokens(%s,%s,%s,%s,%s)",
                   [issuer_id, token_id, label_id, quantity, price_per_unit],
               )
       
       
       def _call_label_sell_sp(label_id, token_id, investor_id, quantity, price_per_unit):
           with connection.cursor() as cursor:
               cursor.execute(
                   "SELECT sp_label_sell_tokens(%s,%s,%s,%s,%s)",
                   [label_id, token_id, investor_id, quantity, price_per_unit],
               )
       
       
       def _call_run_dividend_sp(schedule_id):
           with connection.cursor() as cursor:
               cursor.execute("SELECT sp_run_dividend_schedule(%s)", [schedule_id])
       
       
       class Issuer(models.Model):
           name = models.CharField(max_length=200)
           cash_balance = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
       
           def __str__(self):
               return f"Issuer: {self.name}"
       
           def sell_to_label(self, token, label, quantity, price_per_unit):               """Mint and sell `quantity` tokens to a label at `price_per_unit`.               This increases token.total_minted and transfers funds.               """               if not label.primary_token:                   raise ValueError('Лейблу не назначен основной токен')
               if label.primary_token_id != token.id:
                   raise ValueError('Лейбл может работать только со своим основным токеном')
               quantity = Decimal(quantity)
               total = Decimal(price_per_unit) * quantity                      if _use_postgres_routines():                   _call_issue_tokens_sp(self.id, token.id, label.id, quantity, price_per_unit)
                   token.refresh_from_db()
                   label.refresh_from_db()
                   self.refresh_from_db()
                   return
       
               if label.cash_balance < total:
                   raise ValueError('Label has insufficient funds')
               if token.max_supply is not None and token.total_minted + quantity > token.max_supply:
                   raise ValueError('Exceeds token max supply')
       
               with transaction.atomic():
                   token.total_minted += quantity
                   token.save()
       
                   label.cash_balance -= total
                   label.save()
       
                   self.cash_balance += total
                   self.save()
       
                   holding, _ = Holding.objects.get_or_create(token=token, label=label, defaults={'quantity': Decimal('0')})
                   holding.quantity += quantity
                   holding.save()
       
                   Transaction.objects.create(
                       token=token,
                       tx_type=Transaction.TYPE_ISSUE,
                       quantity=quantity,
                       price_per_unit=price_per_unit,
                       from_name=self.name,
                       to_name=label.name,
                   )
       
       
       class Token(models.Model):
           issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='tokens')
           name = models.CharField(max_length=200)
           symbol = models.CharField(max_length=20)
       
           max_supply = models.DecimalField(max_digits=30, decimal_places=8, null=True, blank=True)
           total_minted = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
       
           # current market reference price (not authoritative)
           price = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
           base_price = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
           is_active = models.BooleanField(default=True)
           created_at = models.DateTimeField(default=timezone.now)
           description = models.TextField(blank=True)
       
           def __str__(self):
               return f"{self.name} ({self.symbol})"
       
           @property
           def available_supply(self):
               if self.max_supply is None:
                   return None
               return self.max_supply - self.total_minted
       
       
       class Emission(models.Model):
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='emissions')
           issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='emissions')
           amount = models.DecimalField(max_digits=30, decimal_places=8)
           price_per_token = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
           comment = models.CharField(max_length=255, blank=True)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"Emission {self.token.symbol} {self.amount}"
       
       
       class DealEmitterLabel(models.Model):
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='deals_emitter_label')
           emitter = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='deals_with_labels')
           label = models.ForeignKey('Label', on_delete=models.CASCADE, related_name='deals_with_emitters')
           amount = models.DecimalField(max_digits=30, decimal_places=8)
           price_per_token = models.DecimalField(max_digits=20, decimal_places=8)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"{self.token.symbol} {self.amount} -> {self.label.name}"
       
       
       class DealLabelInvestor(models.Model):
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='deals_label_investor')
           label = models.ForeignKey('Label', on_delete=models.CASCADE, related_name='deals_with_investors')
           investor = models.ForeignKey('Investor', on_delete=models.CASCADE, related_name='deals_with_labels')
           amount = models.DecimalField(max_digits=30, decimal_places=8)
           price_per_token = models.DecimalField(max_digits=20, decimal_places=8)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"{self.label.name} -> {self.investor.name} {self.token.symbol}"
       
       
       class LabelBalance(models.Model):
           label = models.ForeignKey('Label', on_delete=models.CASCADE, related_name='balances')
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='label_balances')
           amount = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
           updated_at = models.DateTimeField(auto_now=True)
       
           class Meta:
               unique_together = ('label', 'token')
       
           def __str__(self):
               return f"{self.label.name} {self.token.symbol}: {self.amount}"
       
       
       class InvestorBalance(models.Model):
           investor = models.ForeignKey('Investor', on_delete=models.CASCADE, related_name='balances')
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='investor_balances')
           amount = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
           invested_sum = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
           updated_at = models.DateTimeField(auto_now=True)
       
           class Meta:
               unique_together = ('investor', 'token')
       
           def __str__(self):
               return f"{self.investor.name} {self.token.symbol}: {self.amount}"
       
       
       class Payout(models.Model):
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='payouts')
           investor = models.ForeignKey('Investor', on_delete=models.CASCADE, related_name='payouts')
           amount = models.DecimalField(max_digits=20, decimal_places=8)
           percent = models.DecimalField(max_digits=5, decimal_places=2)
           payout_sum = models.DecimalField(max_digits=20, decimal_places=2)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"Payout {self.token.symbol} -> {self.investor.name}"
       
       
       class Label(models.Model):           name = models.CharField(max_length=200)           token_display_name = models.CharField(max_length=200, blank=True, help_text='Имя токена, отображаемое инвестору')           cash_balance = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))           avatar_url = models.URLField(blank=True)           popularity_score = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))           profitability_score = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))           sales_limit = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))           primary_token = models.ForeignKey(               'Token',               on_delete=models.PROTECT,               related_name='assigned_labels',               null=True,
               blank=True,
               help_text='Основной токен, с которым работает лейбл',
           )
           created_at = models.DateTimeField(default=timezone.now, editable=False)           updated_at = models.DateTimeField(auto_now=True)                  def __str__(self):               return f"Label: {self.name}"       
           def sell_to_investor(self, token, investor, quantity, price_per_unit):               if not self.primary_token:                   raise ValueError('Лейблу не назначен основной токен')
               if token.id != self.primary_token_id:
                   raise ValueError('Лейбл может работать только со своим основным токеном')
               quantity = Decimal(quantity)
               total = Decimal(price_per_unit) * quantity                      if _use_postgres_routines():                   _call_label_sell_sp(self.id, token.id, investor.id, quantity, price_per_unit)                   investor.refresh_from_db()
                   self.refresh_from_db()
                   return
       
               holding = Holding.objects.filter(token=token, label=self).first()
               if not holding or holding.quantity < quantity:
                   raise ValueError('Label does not have enough tokens')
               if investor.cash_balance < total:
                   raise ValueError('Investor has insufficient funds')
       
               with transaction.atomic():
                   holding.quantity -= quantity
                   holding.save()
       
                   investor.cash_balance -= total
                   investor.save()
       
                   self.cash_balance += total
                   self.save()
       
                   inv_holding, _ = Holding.objects.get_or_create(token=token, investor=investor, defaults={'quantity': Decimal('0')})
                   inv_holding.quantity += quantity
                   inv_holding.save()
       
                   Transaction.objects.create(
                       token=token,
                       tx_type=Transaction.TYPE_LABEL_TO_INVESTOR,
                       quantity=quantity,
                       price_per_unit=price_per_unit,
                       from_name=self.name,
                       to_name=investor.name,
                   )
       
       
       class Investor(models.Model):
           name = models.CharField(max_length=200)
           cash_balance = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
       
           def __str__(self):
               return f"Investor: {self.name}"
       
           def portfolio_value(self):
               # Sum of current token price * quantity
               holdings = Holding.objects.filter(investor=self)
               total = Decimal('0')
               for h in holdings.select_related('token'):
                   price = h.token.price or Decimal('0')
                   total += price * h.quantity
               return total
       
       
       class Holding(models.Model):
           token = models.ForeignKey(Token, on_delete=models.CASCADE)
           label = models.ForeignKey(Label, on_delete=models.CASCADE, null=True, blank=True)
           investor = models.ForeignKey(Investor, on_delete=models.CASCADE, null=True, blank=True)
           quantity = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
       
           class Meta:
               unique_together = (('token', 'label'), ('token', 'investor'))
       
           def __str__(self):
               owner = self.label or self.investor
               return f"Holding {self.quantity} {self.token.symbol} owned by {owner}"
       
       
       class Transaction(models.Model):
           TYPE_ISSUE = 'ISSUE'
           TYPE_LABEL_TO_INVESTOR = 'LABEL_TO_INVESTOR'
           TYPE_CHOICES = [
               (TYPE_ISSUE, 'Issue'),
               (TYPE_LABEL_TO_INVESTOR, 'Label to Investor'),
           ]
       
           token = models.ForeignKey(Token, on_delete=models.CASCADE)
           tx_type = models.CharField(max_length=40, choices=TYPE_CHOICES)
           quantity = models.DecimalField(max_digits=30, decimal_places=8)
           price_per_unit = models.DecimalField(max_digits=20, decimal_places=8)
           created_at = models.DateTimeField(auto_now_add=True)
       
           from_name = models.CharField(max_length=200, null=True, blank=True)
           to_name = models.CharField(max_length=200, null=True, blank=True)
       
           def __str__(self):
               return f"{self.tx_type} {self.quantity} {self.token.symbol} @ {self.price_per_unit}"
       
       
       class PriceHistory(models.Model):
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='price_history')
           price = models.DecimalField(max_digits=20, decimal_places=8)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"{self.token.symbol} {self.price} @ {self.created_at}"
       
       
       class UserProfile(models.Model):
           ROLE_ISSUER = 'issuer'
           ROLE_LABEL = 'label'
           ROLE_INVESTOR = 'investor'
           ROLE_CHOICES = [
               (ROLE_ISSUER, 'Issuer'),
               (ROLE_LABEL, 'Label'),
               (ROLE_INVESTOR, 'Investor'),
           ]
       
           user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='userprofile')
           role = models.CharField(max_length=20, choices=ROLE_CHOICES)
           issuer = models.ForeignKey(Issuer, on_delete=models.SET_NULL, null=True, blank=True)
           label = models.ForeignKey(Label, on_delete=models.SET_NULL, null=True, blank=True)
           investor = models.ForeignKey(Investor, on_delete=models.SET_NULL, null=True, blank=True)
       
           def __str__(self):
               return f"Profile {self.user.username} ({self.role})"
       
       
       class UserPreference(models.Model):
           """Персональные настройки интерфейса и поведения клиента."""
       
           THEME_LIGHT = 'light'
           THEME_DARK = 'dark'
       
           DATE_FMT_CHOICES = [               ('DD.MM.YYYY', 'DD.MM.YYYY'),               ('YYYY-MM-DD', 'YYYY-MM-DD'),           ]           TIME_FMT_CHOICES = [               ('24h', '24-hour (23:59)'),               ('12h', '12-hour (11:59 PM)'),           ]                  user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')           theme = models.CharField(max_length=20, default=THEME_LIGHT)           date_format = models.CharField(max_length=20, choices=DATE_FMT_CHOICES, default='DD.MM.YYYY')           time_format = models.CharField(max_length=10, choices=TIME_FMT_CHOICES, default='24h')           number_format = models.CharField(max_length=20, default='1 234,56')           page_size = models.PositiveIntegerField(default=20, validators=[MinValueValidator(5), MaxValueValidator(200)])
           default_currency = models.CharField(max_length=10, default='USD')           telegram_chat_id = models.CharField(max_length=32, blank=True, default='')           hotkeys = models.JSONField(default=dict, blank=True)           saved_filters = models.JSONField(default=dict, blank=True)           created_at = models.DateTimeField(auto_now_add=True)
           updated_at = models.DateTimeField(auto_now=True)
       
           def __str__(self):
               return f"Preferences for {self.user.username}"
       
       
       class TokenOrder(models.Model):
           """Заявка на операции с токенами (лейбл ↔ эмитент, инвестор ↔ лейбл)."""
       
           TYPE_LABEL_PURCHASE = 'LABEL_PURCHASE'
           TYPE_INVESTOR_PURCHASE = 'INVESTOR_PURCHASE'
           TYPE_INVESTOR_SELL = 'INVESTOR_SELL'
           TYPE_CHOICES = [
               (TYPE_LABEL_PURCHASE, 'Label purchase from issuer'),
               (TYPE_INVESTOR_PURCHASE, 'Investor purchase from label'),
               (TYPE_INVESTOR_SELL, 'Investor sell back to label'),
           ]
       
           STATUS_NEW = 'NEW'
           STATUS_APPROVED = 'APPROVED'           STATUS_WAIT_PAYMENT = 'WAIT_PAYMENT'           STATUS_REJECTED = 'REJECTED'           STATUS_FILLED = 'FILLED'           STATUS_CHOICES = [               (STATUS_NEW, 'New'),               (STATUS_APPROVED, 'Approved'),               (STATUS_WAIT_PAYMENT, 'Waiting payment'),               (STATUS_REJECTED, 'Rejected'),               (STATUS_FILLED, 'Filled'),           ]                  PAYMENT_SBP = 'sbp'           PAYMENT_CARD = 'card'           PAYMENT_OTHER = 'other'           PAYMENT_METHOD_CHOICES = [               (PAYMENT_SBP, 'СБП'),               (PAYMENT_CARD, 'Банковская карта'),               (PAYMENT_OTHER, 'Другие'),           ]       
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='orders')
           issuer = models.ForeignKey(Issuer, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
           label = models.ForeignKey(Label, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
           investor = models.ForeignKey(Investor, on_delete=models.SET_NULL, null=True, blank=True, related_name='orders')
           order_type = models.CharField(max_length=32, choices=TYPE_CHOICES)
           status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
           quantity = models.DecimalField(max_digits=30, decimal_places=8, validators=[MinValueValidator(Decimal('0.00000001'))])
           price_per_unit = models.DecimalField(max_digits=20, decimal_places=8, validators=[MinValueValidator(Decimal('0.00000001'))])
           created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_orders')
           notes = models.TextField(blank=True)
           created_at = models.DateTimeField(auto_now_add=True)
           processed_at = models.DateTimeField(null=True, blank=True)
           reserved_amount = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
           investment_amount = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)           investment_term_days = models.PositiveIntegerField(null=True, blank=True)           payment_method = models.CharField(max_length=16, choices=PAYMENT_METHOD_CHOICES, blank=True)           payment_reference = models.CharField(max_length=255, blank=True)           paid_at = models.DateTimeField(null=True, blank=True)       
           class Meta:
               indexes = [
                   models.Index(fields=['token', 'order_type']),
                   models.Index(fields=['status']),
               ]
       
           def clean(self):
               if self.order_type == self.TYPE_LABEL_PURCHASE and not (self.issuer and self.label):
                   raise ValueError('Label purchase must reference issuer and label')
               if self.order_type in (self.TYPE_INVESTOR_PURCHASE, self.TYPE_INVESTOR_SELL) and not (self.label and self.investor):
                   raise ValueError('Investor operations require label and investor references')
       
           def __str__(self):
               return f"Order {self.id} {self.order_type} {self.quantity} {self.token.symbol}"
       
       
       class DividendPayout(models.Model):
           """Конкретное начисление процентов инвестору."""
       
           STATUS_PENDING = 'PENDING'
           STATUS_PAID = 'PAID'
           STATUS_FAILED = 'FAILED'
           STATUS_CHOICES = [
               (STATUS_PENDING, 'Pending'),
               (STATUS_PAID, 'Paid'),
               (STATUS_FAILED, 'Failed'),
           ]
       
           schedule = models.ForeignKey('DividendSchedule', on_delete=models.CASCADE, related_name='payouts')
           investor = models.ForeignKey(Investor, on_delete=models.CASCADE, related_name='dividend_payouts')
           holding_quantity = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
           payout_amount = models.DecimalField(max_digits=20, decimal_places=2, default=Decimal('0.00'))
           status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
           created_at = models.DateTimeField(auto_now_add=True)
           paid_at = models.DateTimeField(null=True, blank=True)
       
           class Meta:
               unique_together = ('schedule', 'investor')
       
           def __str__(self):
               return f"Payout {self.schedule.token.symbol} -> {self.investor.name} ({self.status})"
       
       
       class DividendSchedule(models.Model):
           """План начисления процентов по конкретному токену."""
       
           STATUS_PLANNED = 'PLANNED'
           STATUS_EXECUTED = 'EXECUTED'
           STATUS_CANCELLED = 'CANCELLED'
           STATUS_CHOICES = [
               (STATUS_PLANNED, 'Planned'),
               (STATUS_EXECUTED, 'Executed'),
               (STATUS_CANCELLED, 'Cancelled'),
           ]
       
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='dividend_schedules')
           percentage = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(Decimal('0.01')), MaxValueValidator(Decimal('100'))])
           scheduled_for = models.DateTimeField()
           description = models.CharField(max_length=255, blank=True)
           status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PLANNED)
           created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_dividend_schedules')
           executed_at = models.DateTimeField(null=True, blank=True)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"Dividend {self.percentage}% for {self.token.symbol} on {self.scheduled_for.date()}"
       
           def execute_schedule(self):
               """Запуск начисления: для Postgres вызывает функцию, иначе выполняет ORM-расчёт."""
               if self.status != self.STATUS_PLANNED:
                   raise ValueError('Schedule already processed')
       
               if _use_postgres_routines():
                   _call_run_dividend_sp(self.id)
                   self.refresh_from_db()
                   return
       
               price = self.token.price or Decimal('0')
               percentage = self.percentage / Decimal('100')
       
               with transaction.atomic():
                   holdings = (
                       Holding.objects.select_for_update()
                       .filter(token=self.token, investor__isnull=False)
                       .select_related('investor')
                   )
                   for holding in holdings:
                       qty = holding.quantity or Decimal('0')
                       amount = qty * price * percentage
                       if amount <= 0:
                           continue
                       investor = holding.investor
                       investor.cash_balance += amount
                       investor.save(update_fields=['cash_balance'])
                       DividendPayout.objects.update_or_create(
                           schedule=self,
                           investor=investor,
                           defaults={
                               'holding_quantity': qty,
                               'payout_amount': amount,
                               'status': DividendPayout.STATUS_PAID,
                               'paid_at': timezone.now(),
                           },
                       )
                   self.status = self.STATUS_EXECUTED
                   self.executed_at = timezone.now()
                   self.save(update_fields=['status', 'executed_at'])
       
       
       class AnalyticsSnapshot(models.Model):
           """Сводные значения для отчётности/визуализаций."""
       
           token = models.ForeignKey(Token, on_delete=models.CASCADE, related_name='analytics_snapshots')
           as_of = models.DateTimeField()
           total_labels = models.PositiveIntegerField(default=0)
           total_investors = models.PositiveIntegerField(default=0)
           label_inventory = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
           investor_inventory = models.DecimalField(max_digits=30, decimal_places=8, default=Decimal('0'))
           average_price = models.DecimalField(max_digits=20, decimal_places=8, default=Decimal('0'))
           notes = models.CharField(max_length=255, blank=True)
           payload = models.JSONField(default=dict, blank=True)
           created_at = models.DateTimeField(auto_now_add=True)
       
           class Meta:
               unique_together = ('token', 'as_of')
               indexes = [models.Index(fields=['as_of'])]
       
           def __str__(self):
               return f"Snapshot {self.token.symbol} @ {self.as_of.isoformat()}"
       
       
       class Announcement(models.Model):
           AUDIENCE_ALL = 'all'
           AUDIENCE_LABEL = 'label'
           AUDIENCE_INVESTOR = 'investor'
           AUDIENCE_CHOICES = [
               (AUDIENCE_ALL, 'Все'),
               (AUDIENCE_LABEL, 'Лейблы'),
               (AUDIENCE_INVESTOR, 'Инвесторы'),
           ]
       
           issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='announcements')
           title = models.CharField(max_length=200)
           message = models.TextField()
           audience = models.CharField(max_length=20, choices=AUDIENCE_CHOICES, default=AUDIENCE_ALL)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"{self.title} ({self.audience})"
       
       
       class TokenCreationRequest(models.Model):
           STATUS_NEW = 'NEW'
           STATUS_APPROVED = 'APPROVED'
           STATUS_REJECTED = 'REJECTED'
           STATUS_FULFILLED = 'FULFILLED'
           STATUS_CHOICES = [
               (STATUS_NEW, 'Новый'),
               (STATUS_APPROVED, 'Одобрен'),
               (STATUS_REJECTED, 'Отклонён'),
               (STATUS_FULFILLED, 'Выпущен'),
           ]
       
           issuer = models.ForeignKey(Issuer, on_delete=models.CASCADE, related_name='token_requests')
           label = models.ForeignKey(Label, on_delete=models.SET_NULL, null=True, blank=True, related_name='token_requests')
           token_name = models.CharField(max_length=200)
           symbol = models.CharField(max_length=20)
           quantity = models.DecimalField(max_digits=30, decimal_places=8)
           price = models.DecimalField(max_digits=20, decimal_places=8)
           description = models.TextField(blank=True)
           status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_NEW)
           created_at = models.DateTimeField(auto_now_add=True)
       
           def __str__(self):
               return f"Запрос {self.token_name} ({self.status})"
       
       ```
       
       ---
       
       ## Файл: `tokens\permissions.py`
       
       ```py
       from rest_framework import permissions
       
       
       class IsIssuer(permissions.BasePermission):
           def has_permission(self, request, view):
               profile = getattr(request.user, 'userprofile', None)
               return profile is not None and profile.role == profile.ROLE_ISSUER and profile.issuer is not None
       
       
       class IsLabel(permissions.BasePermission):
           def has_permission(self, request, view):
               profile = getattr(request.user, 'userprofile', None)
               return profile is not None and profile.role == profile.ROLE_LABEL and profile.label is not None
       
       
       class IsInvestor(permissions.BasePermission):
           def has_permission(self, request, view):
               profile = getattr(request.user, 'userprofile', None)
               return profile is not None and profile.role == profile.ROLE_INVESTOR and profile.investor is not None
       
       ```
       
       ---
       
       ## Файл: `tokens\serializers.py`
       
       ```py
       from decimal import Decimal
       
       from rest_framework import serializers       from django.db.models import Sum       from django.contrib.auth.models import User       from django.utils.crypto import get_random_string       from django.utils.text import slugify       from rest_framework_simplejwt.serializers import TokenObtainPairSerializer       from rest_framework.exceptions import AuthenticationFailed       from .models import (
           Issuer,
           Token,
           Label,
           Investor,
           Holding,
           Transaction,
           PriceHistory,
           UserProfile,
           UserPreference,
           TokenOrder,
           DividendSchedule,
           DividendPayout,
           AnalyticsSnapshot,
           Announcement,
           TokenCreationRequest,
           Emission,
           DealEmitterLabel,
           DealLabelInvestor,
           LabelBalance,
           InvestorBalance,
           Payout,
       )
       from .utils import get_primary_issuer
       
       
       def _mask_sensitive(value):           if not value:
               return value
           raw = str(value)
           if len(raw) <= 4:
               return "*" * len(raw)
           return f"{raw[:2]}{'*' * (len(raw) - 4)}{raw[-2:]}"                     class UsernameOrEmailTokenObtainPairSerializer(TokenObtainPairSerializer):           """JWT login by username or email. No Telegram checks are used."""                  def validate(self, attrs):               login_value = (attrs.get(self.username_field) or '').strip()               if '@' in login_value:                   user = User.objects.filter(email__iexact=login_value).first()                   if user:                       attrs[self.username_field] = user.get_username()               try:                   return super().validate(attrs)               except AuthenticationFailed as exc:                   raise AuthenticationFailed('Неверный логин или пароль') from exc       
       
       class IssuerSerializer(serializers.ModelSerializer):
           class Meta:
               model = Issuer
               fields = '__all__'
       
       
       class TokenSerializer(serializers.ModelSerializer):
           class Meta:
               model = Token
               fields = '__all__'
       
       
       class EmissionSerializer(serializers.ModelSerializer):
           class Meta:
               model = Emission
               fields = '__all__'
       
       
       class LabelSerializer(serializers.ModelSerializer):
           class Meta:
               model = Label
               fields = '__all__'
       
       
       class InvestorSerializer(serializers.ModelSerializer):
           class Meta:
               model = Investor
               fields = '__all__'
       
       
       class HoldingSerializer(serializers.ModelSerializer):
           token = TokenSerializer(read_only=True)
       
           class Meta:
               model = Holding
               fields = '__all__'
       
       
       class TransactionSerializer(serializers.ModelSerializer):
           class Meta:
               model = Transaction
               fields = '__all__'
       
       
       class PriceHistorySerializer(serializers.ModelSerializer):
           class Meta:
               model = PriceHistory
               fields = '__all__'
       
       
       class UserPreferenceSerializer(serializers.ModelSerializer):
           def validate_telegram_chat_id(self, value):
               if value in (None, ''):
                   return ''
               if not str(value).lstrip('-').isdigit():
                   raise serializers.ValidationError('telegram_chat_id должен быть числом (ID чата Telegram).')
               return str(value)
       
           class Meta:
               model = UserPreference
               fields = '__all__'
               read_only_fields = ('user', 'created_at', 'updated_at')
       
       
       class TokenOrderSerializer(serializers.ModelSerializer):
           class Meta:
               model = TokenOrder
               fields = '__all__'
               read_only_fields = ('created_at', 'processed_at', 'created_by')
       
           def to_representation(self, instance):
               data = super().to_representation(instance)
               data['payment_reference'] = _mask_sensitive(data.get('payment_reference'))
               return data
       
       
       class DividendScheduleSerializer(serializers.ModelSerializer):
           class Meta:
               model = DividendSchedule
               fields = '__all__'
               read_only_fields = ('created_by', 'created_at', 'executed_at')
       
       
       class DividendPayoutSerializer(serializers.ModelSerializer):
           class Meta:
               model = DividendPayout
               fields = '__all__'
               read_only_fields = ('created_at', 'paid_at')
       
       
       class AnalyticsSnapshotSerializer(serializers.ModelSerializer):
           class Meta:
               model = AnalyticsSnapshot
               fields = '__all__'
               read_only_fields = ('created_at',)
       
       
       class AnnouncementSerializer(serializers.ModelSerializer):
           class Meta:
               model = Announcement
               fields = '__all__'
               read_only_fields = ('issuer', 'created_at')
       
       
       class TokenCreationRequestSerializer(serializers.ModelSerializer):
           class Meta:
               model = TokenCreationRequest
               fields = '__all__'
               read_only_fields = ('issuer', 'status', 'created_at')
       
       
       class LabelTokenSerializer(serializers.ModelSerializer):
           issuer = serializers.CharField(source='issuer.name')
           available = serializers.SerializerMethodField()
           display_name = serializers.SerializerMethodField()
           purchased_amount = serializers.SerializerMethodField()
       
           class Meta:
               model = Token
               fields = (
                   'id',
                   'name',
                   'display_name',
                   'symbol',
                   'description',
                   'price',
                   'issuer',
                   'purchased_amount',
                   'available',
                   'max_supply',
                   'total_minted',
               )
       
           def get_available(self, obj):
               if obj.max_supply is None:
                   return None
               return max((obj.max_supply or Decimal('0')) - (obj.total_minted or Decimal('0')), Decimal('0'))
       
           def get_display_name(self, obj):
               label = self.context.get('label')
               if label and label.token_display_name:
                   return label.token_display_name
               return obj.name
       
           def get_purchased_amount(self, obj):
               label = self.context.get('label')
               if not label:
                   return Decimal('0')
               agg = DealEmitterLabel.objects.filter(label=label, token=obj).aggregate(total=Sum('amount'))
               return agg['total'] or Decimal('0')
       
       
       class LabelPurchaseSerializer(serializers.Serializer):
           quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
           price = serializers.DecimalField(max_digits=20, decimal_places=8)
           comment = serializers.CharField(required=False, allow_blank=True)
       
           def validate_quantity(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Quantity must be positive')
               return value
       
           def validate_price(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Price must be positive')
               return value
       
       
       class LabelOrderSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           issuer_name = serializers.CharField(source='issuer.name', read_only=True)
           status_display = serializers.CharField(source='get_status_display', read_only=True)
           can_pay = serializers.SerializerMethodField()
           can_cancel = serializers.SerializerMethodField()
       
           class Meta:
               model = TokenOrder
               fields = (
                   'id',
                   'token_symbol',
                   'issuer_name',
                   'quantity',
                   'price_per_unit',
                    'reserved_amount',
                   'status',
                   'status_display',
                   'order_type',
                   'created_at',
                   'processed_at',
                   'notes',
                   'payment_method',
                   'payment_reference',
                   'paid_at',
                   'can_pay',
                   'can_cancel',
               )
       
           def to_representation(self, instance):
               data = super().to_representation(instance)
               data['payment_reference'] = _mask_sensitive(data.get('payment_reference'))
               return data
       
           def get_can_pay(self, obj):
               return obj.order_type == TokenOrder.TYPE_LABEL_PURCHASE and obj.status == TokenOrder.STATUS_WAIT_PAYMENT
       
           def get_can_cancel(self, obj):
               return obj.status in (TokenOrder.STATUS_NEW, TokenOrder.STATUS_WAIT_PAYMENT)
       
       
       class LabelDealSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           issuer_name = serializers.CharField(source='issuer.name', read_only=True)
       
           class Meta:
               model = TokenOrder
               fields = (
                   'id',
                   'token_symbol',
                   'issuer_name',
                   'quantity',
                   'price_per_unit',
                   'status',
                   'created_at',
                   'processed_at',
               )
       
       
       class LabelHistorySerializer(serializers.Serializer):
           timestamp = serializers.DateTimeField()
           event_type = serializers.CharField()
           description = serializers.CharField()
           amount = serializers.DecimalField(max_digits=20, decimal_places=2, allow_null=True)
       
       
       class LabelProfileSerializer(serializers.ModelSerializer):
           class Meta:
               model = Label
               fields = ('name', 'token_display_name', 'cash_balance', 'sales_limit', 'avatar_url', 'popularity_score', 'profitability_score')
       
       
       class InvestorPurchaseSerializer(serializers.Serializer):
           label_id = serializers.IntegerField()
           quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
           price = serializers.DecimalField(max_digits=20, decimal_places=8)
           investment_amount = serializers.DecimalField(max_digits=20, decimal_places=2, required=False, allow_null=True)
           investment_term_days = serializers.IntegerField(required=False, allow_null=True, min_value=1)
           comment = serializers.CharField(required=False, allow_blank=True)
       
           def validate_quantity(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Quantity must be positive')
               return value
       
           def validate_price(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Price must be positive')
               return value
       
           def validate_investment_amount(self, value):
               if value is not None and value <= 0:
                   raise serializers.ValidationError('Investment amount must be positive')
               return value
       
       
       class LabelInvestorOrderSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           investor_name = serializers.CharField(source='investor.name', read_only=True)
           status_display = serializers.CharField(source='get_status_display', read_only=True)
           can_approve = serializers.SerializerMethodField()
           reason = serializers.SerializerMethodField()
       
           class Meta:
               model = TokenOrder
               fields = (
                   'id',
                   'token_symbol',
                   'investor_name',
                   'quantity',
                   'price_per_unit',
                   'status',
                   'status_display',
                   'created_at',
                   'processed_at',
                   'reserved_amount',
                   'investment_amount',
                   'investment_term_days',
                   'can_approve',
                   'reason',
               )
       
           def _available_amount(self, obj):
               balance_map = self.context.get('balance_map') or {}
               return balance_map.get(obj.token_id, Decimal('0'))
       
           def get_can_approve(self, obj):
               available = self._available_amount(obj)
               quantity = obj.quantity or Decimal('0')
               return available >= quantity
       
           def get_reason(self, obj):
               if not self.get_can_approve(obj):
                   return 'Not enough tokens on balance. Pay your issuer order first.'
               return ''
       
       
       class InvestorOrderSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           label_name = serializers.CharField(source='label.name', read_only=True)
           status_display = serializers.CharField(source='get_status_display', read_only=True)
       
           class Meta:
               model = TokenOrder
               fields = (
                   'id',
                   'token_symbol',
                   'label_name',
                   'quantity',
                   'price_per_unit',
                   'status',
                   'status_display',
                   'created_at',
                   'processed_at',
                   'investment_amount',
                   'investment_term_days',
                   'notes',
               )
       
       
       class EmitterLabelOrderSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           label_name = serializers.CharField(source='label.name', read_only=True)
           status_display = serializers.CharField(source='get_status_display', read_only=True)
       
           class Meta:
               model = TokenOrder
               fields = (
                   'id',
                   'token_symbol',
                   'label_name',
                   'quantity',
                   'price_per_unit',
                   'status',
                   'status_display',
                   'payment_method',
                   'payment_reference',
                   'paid_at',
                   'created_at',
                   'processed_at',
                   'notes',
               )
       
           def to_representation(self, instance):
               data = super().to_representation(instance)
               data['payment_reference'] = _mask_sensitive(data.get('payment_reference'))
               return data
       
       
       class TokenCreateSerializer(serializers.Serializer):
           name = serializers.CharField(max_length=200)
           symbol = serializers.CharField(max_length=20)
           description = serializers.CharField(allow_blank=True, required=False)
           max_supply = serializers.DecimalField(max_digits=30, decimal_places=8, required=False, allow_null=True)
           base_price = serializers.DecimalField(max_digits=20, decimal_places=8)
           initial_amount = serializers.DecimalField(max_digits=30, decimal_places=8, required=False, allow_null=True)
           emission_price = serializers.DecimalField(max_digits=20, decimal_places=8, required=False, allow_null=True)
           emission_comment = serializers.CharField(max_length=255, required=False, allow_blank=True)
       
       
       class EmitterDealSerializer(serializers.Serializer):
           token_id = serializers.IntegerField()
           label_id = serializers.IntegerField()
           amount = serializers.DecimalField(max_digits=30, decimal_places=8)
           price_per_token = serializers.DecimalField(max_digits=20, decimal_places=8)
           comment = serializers.CharField(required=False, allow_blank=True)
       
       
       class LabelSaleSerializer(serializers.Serializer):
           investor_id = serializers.IntegerField()
           amount = serializers.DecimalField(max_digits=30, decimal_places=8)
           price_per_token = serializers.DecimalField(max_digits=20, decimal_places=8)
           comment = serializers.CharField(required=False, allow_blank=True)
       
       
       class LabelBalanceSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           token_name = serializers.CharField(source='token.name', read_only=True)
           token_id = serializers.IntegerField(source='token.id', read_only=True)
       
           class Meta:
               model = LabelBalance
               fields = ('token_id', 'token_symbol', 'token_name', 'amount', 'updated_at')
       
       
       class InvestorBalanceSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           token_name = serializers.CharField(source='token.name', read_only=True)
       
           class Meta:
               model = InvestorBalance
               fields = ('token_symbol', 'token_name', 'amount', 'invested_sum', 'updated_at')
       
       
       class DealEmitterLabelSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           label_name = serializers.CharField(source='label.name', read_only=True)
       
           class Meta:
               model = DealEmitterLabel
               fields = ('id', 'token_symbol', 'label_name', 'amount', 'price_per_token', 'created_at')
       
       
       class DealLabelInvestorSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
           investor_name = serializers.CharField(source='investor.name', read_only=True)
       
           class Meta:
               model = DealLabelInvestor
               fields = ('id', 'token_symbol', 'investor_name', 'amount', 'price_per_token', 'created_at')
       
       
       class PayoutSerializer(serializers.ModelSerializer):
           token_symbol = serializers.CharField(source='token.symbol', read_only=True)
       
           class Meta:
               model = Payout
               fields = ('id', 'token_symbol', 'amount', 'percent', 'payout_sum', 'created_at')
       
       
       class IssuerSellSerializer(serializers.Serializer):
           token_id = serializers.IntegerField()
           label_id = serializers.IntegerField()
           quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
           price_per_unit = serializers.DecimalField(max_digits=20, decimal_places=8)
       
           def validate_quantity(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Quantity must be positive')
               return value
       
           def validate_price_per_unit(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Price must be positive')
               return value
       
       
       class LabelSellSerializer(serializers.Serializer):
           investor_id = serializers.IntegerField()
           quantity = serializers.DecimalField(max_digits=30, decimal_places=8)
           price_per_unit = serializers.DecimalField(max_digits=20, decimal_places=8)
       
           def validate_quantity(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Quantity must be positive')
               return value
       
           def validate_price_per_unit(self, value):
               if value <= 0:
                   raise serializers.ValidationError('Price must be positive')
               return value
       
       
       class UserSerializer(serializers.ModelSerializer):
           class Meta:
               model = User
               fields = ('id', 'username', 'email', 'first_name', 'last_name')
       
       
       class UserProfileSerializer(serializers.ModelSerializer):
           class Meta:
               model = UserProfile
               fields = '__all__'
       
       
       class RegistrationSerializer(serializers.Serializer):
           username = serializers.CharField(max_length=150)
           password = serializers.CharField(write_only=True, min_length=8)
           email = serializers.EmailField(allow_blank=True, required=False)
           first_name = serializers.CharField(allow_blank=True, required=False)
           last_name = serializers.CharField(allow_blank=True, required=False)
           role = serializers.ChoiceField(choices=UserProfile.ROLE_CHOICES)
           label_id = serializers.IntegerField(required=False, allow_null=True)
           investor_id = serializers.IntegerField(required=False, allow_null=True)
           token_id = serializers.IntegerField(required=False, allow_null=True)
           label_name = serializers.CharField(max_length=200, required=False, allow_blank=True)
       
           def __init__(self, *args, **kwargs):
               super().__init__(*args, **kwargs)
               self._label_token = None
               self._requested_label = None
               self._auto_token_payload = None
       
           def validate(self, attrs):
               role = attrs.get('role')
               token_id = attrs.get('token_id')
               label_id = attrs.get('label_id')
               self._label_token = None
               self._requested_label = None
               self._auto_token_payload = None
       
               if role == UserProfile.ROLE_LABEL:
                   label = None
                   if label_id:
                       try:
                           label = Label.objects.get(pk=label_id)
                       except Label.DoesNotExist as exc:
                           raise serializers.ValidationError({'label_id': 'Лейбл не найден'}) from exc
                       self._requested_label = label
       
                   if label and label.primary_token_id:
                       self._label_token = label.primary_token
                       if token_id and token_id != label.primary_token_id:
                           raise serializers.ValidationError({'token_id': 'Лейбл уже привязан к другому токену'})
                   if token_id:
                       try:
                           token = Token.objects.get(pk=token_id)
                       except Token.DoesNotExist as exc:
                           raise serializers.ValidationError({'token_id': 'Токен не найден'}) from exc
                       self._label_token = token
                   label_name = attrs.get('label_name', '').strip()
                   if not label and not label_name:
                       raise serializers.ValidationError({'label_name': 'Введите название лейбла'})
       
                   if not self._label_token:
                       base_label_name = label_name or (label.name if label else attrs.get('username', 'label'))
                       token_readable = f"{base_label_name}_token"
                       token_slug = slugify(token_readable)[:20].upper() or 'LABELTOKEN'
                       self._auto_token_payload = {
                           'name': token_readable,
                           'symbol': token_slug,
                       }
       
               return attrs
       
           def validate_username(self, value):
               if User.objects.filter(username=value).exists():
                   raise serializers.ValidationError('A user with that username already exists')
               return value
       
           def create(self, validated_data):
               username = validated_data['username']
               password = validated_data['password']
               email = validated_data.get('email', '')
               first_name = validated_data.get('first_name', '')
               last_name = validated_data.get('last_name', '')
               role = validated_data['role']
       
               user = User.objects.create(username=username, email=email, first_name=first_name, last_name=last_name)
               user.set_password(password)
               user.save()
       
               profile = UserProfile.objects.create(user=user, role=role)
       
               label_id = validated_data.get('label_id')
               investor_id = validated_data.get('investor_id')
               if label_id and not self._requested_label:
                   try:
                       self._requested_label = Label.objects.get(pk=label_id)
                   except Label.DoesNotExist:
                       self._requested_label = None
               if self._requested_label:
                   profile.label = self._requested_label
               if investor_id and Investor.objects.filter(pk=investor_id).exists():
                   profile.investor_id = investor_id
       
               # If role corresponds to a domain object and none provided, create one automatically
               if role == UserProfile.ROLE_INVESTOR and profile.investor is None:
                   inv = Investor.objects.create(name=username)
                   profile.investor = inv
               if role == UserProfile.ROLE_LABEL:
                   label_name = validated_data.get('label_name', '').strip() or username
                   if profile.label is None:
                       defaults = {'name': label_name}
                       profile.label = Label.objects.create(**defaults)
                   else:
                       if label_name and profile.label.name != label_name:
                           profile.label.name = label_name
                           profile.label.save(update_fields=['name'])
       
                   if self._label_token is None and self._auto_token_payload:
                       issuer = get_primary_issuer()
                       token_defaults = {
                           'issuer': issuer,
                           'name': self._auto_token_payload['name'],
                           'symbol': self._auto_token_payload['symbol'],
                           'price': Decimal('0'),
                           'base_price': Decimal('0'),
                           'description': f"Токен для лейбла {label_name}",
                       }
                       self._label_token = Token.objects.create(**token_defaults)
       
                   if self._label_token and profile.label.primary_token_id != self._label_token.id:
                       profile.label.primary_token = self._label_token
                       profile.label.save(update_fields=['primary_token'])
               if role == UserProfile.ROLE_ISSUER:
                   issuer = get_primary_issuer()
                   if profile.issuer_id != issuer.id:
                       profile.issuer = issuer
               profile.save()
       
               return user
       
       
       class PasswordResetSerializer(serializers.Serializer):
           telegram_chat_id = serializers.CharField(required=True, allow_blank=False)
           new_password = serializers.CharField(write_only=True, min_length=8, required=False)
       
           def validate(self, attrs):
               chat_id = (attrs.get('telegram_chat_id') or '').strip()
               if not chat_id.lstrip('-').isdigit():
                   raise serializers.ValidationError('telegram_chat_id ?????? ???? ??????.')
       
               prefs = UserPreference.objects.filter(telegram_chat_id=chat_id).select_related('user')
               count = prefs.count()
               if count == 0:
                   raise serializers.ValidationError('???????????? ? ????? telegram_chat_id ?? ??????.')
               if count > 1:
                   raise serializers.ValidationError('telegram_chat_id ?? ????????. ?????????? ? ??????????????.')
       
               self._user = prefs.first().user
               return attrs
       
           def save(self, **kwargs):
               user = getattr(self, '_user', None)
               if not user:
                   chat_id = (self.validated_data.get('telegram_chat_id') or '').strip()
                   pref = UserPreference.objects.filter(telegram_chat_id=chat_id).select_related('user').first()
                   user = pref.user if pref else None
               if not user:
                   raise serializers.ValidationError('???????????? ?? ??????.')
       
               new_password = self.validated_data.get('new_password') or get_random_string(12)
               self._plain_password = new_password
               user.set_password(new_password)
               user.save(update_fields=['password'])
               return user
       
           @property
           def plain_password(self):
               return getattr(self, '_plain_password', None)
       
       ```
       
       ---
       
       ## Файл: `tokens\signals.py`
       
       ```py
       import json       from typing import Any              from django.db import connection       from django.db.models.signals import post_delete, post_save, pre_save       from django.dispatch import receiver       from django.forms.models import model_to_dict       from django.core.serializers.json import DjangoJSONEncoder              from .audit_context import get_current_username       from .models import PriceHistory, Holding, Token, Transaction                     _TABLE_EXISTS_CACHE: dict[str, bool] = {}                     def _table_exists(table_name: str = "audit_log") -> bool:           if table_name in _TABLE_EXISTS_CACHE:               return _TABLE_EXISTS_CACHE[table_name]           with connection.cursor() as cursor:               tables = connection.introspection.table_names(cursor)           exists = table_name in tables           _TABLE_EXISTS_CACHE[table_name] = exists           return exists                     def _serialize_instance(instance: Any) -> dict[str, Any]:           data = model_to_dict(instance)           data["id"] = instance.pk           return data                     def _write_audit(action: str, table_name: str, row_id: Any, before_data: Any, after_data: Any) -> None:           if connection.vendor == "postgresql":               # PostgreSQL audit is written by DB triggers.               return           if not _table_exists("audit_log"):               return                  username = get_current_username()           before_payload = json.dumps(before_data, ensure_ascii=False, cls=DjangoJSONEncoder) if before_data is not None else None           after_payload = json.dumps(after_data, ensure_ascii=False, cls=DjangoJSONEncoder) if after_data is not None else None           with connection.cursor() as cursor:               cursor.execute(                   """                   INSERT INTO audit_log (username, action, table_name, row_id, before_data, after_data)                   VALUES (%s, %s, %s, %s, %s, %s)                   """,                   [username, action, table_name, str(row_id) if row_id is not None else "", before_payload, after_payload],               )                     @receiver(pre_save, sender=Token)       @receiver(pre_save, sender=Holding)       @receiver(pre_save, sender=Transaction)       @receiver(pre_save, sender=PriceHistory)       def capture_before_state(sender, instance, **kwargs):           if not instance.pk:               instance._audit_before = None               return           try:               prev = sender.objects.get(pk=instance.pk)               instance._audit_before = _serialize_instance(prev)           except sender.DoesNotExist:               instance._audit_before = None                     @receiver(post_save, sender=Token)       @receiver(post_save, sender=Holding)       @receiver(post_save, sender=Transaction)       @receiver(post_save, sender=PriceHistory)       def audit_save(sender, instance, created, **kwargs):           action = "INSERT" if created else "UPDATE"           before_data = None if created else getattr(instance, "_audit_before", None)           after_data = _serialize_instance(instance)           _write_audit(action, instance._meta.db_table, instance.pk, before_data, after_data)                     @receiver(post_delete, sender=Token)       @receiver(post_delete, sender=Holding)       @receiver(post_delete, sender=Transaction)       @receiver(post_delete, sender=PriceHistory)       def audit_delete(sender, instance, **kwargs):           before_data = _serialize_instance(instance)           _write_audit("DELETE", instance._meta.db_table, instance.pk, before_data, None)       
       ```
       
       ---
       
       ## Файл: `tokens\static\common\theme_preferences.js`
       
       ```js
       (() => {         const themeSelect = document.getElementById('theme-select');         const dateFormatSelect = document.getElementById('date-format-select');         const timeFormatSelect = document.getElementById('time-format-select');         const telegramChatInput = document.getElementById('telegram-chat-id');         const saveButton = document.getElementById('theme-save-btn');         const messageNode = document.getElementById('theme-message');                if (!saveButton && !themeSelect && !dateFormatSelect && !timeFormatSelect && !telegramChatInput) {           return;         }                function getCookie(name) {           const value = `; ${document.cookie}`;           const parts = value.split(`; ${name}=`);           if (parts.length === 2) {             return decodeURIComponent(parts.pop().split(';').shift());           }           return '';         }                function setMessage(text, isError) {           if (!messageNode) {             return;           }           messageNode.textContent = text || '';           messageNode.style.color = isError ? 'var(--danger)' : 'var(--muted)';         }                function normalizeTheme(value) {           return value === 'light' ? 'light' : 'dark';         }                function normalizeDateFormat(value) {           return value === 'YYYY-MM-DD' ? 'YYYY-MM-DD' : 'DD.MM.YYYY';         }                function normalizeTimeFormat(value) {           return value === '12h' ? '12h' : '24h';         }                function formatDateByMask(dateObj, mask) {           const dd = String(dateObj.getDate()).padStart(2, '0');           const mm = String(dateObj.getMonth() + 1).padStart(2, '0');           const yyyy = String(dateObj.getFullYear());           if (mask === 'YYYY-MM-DD') {             return `${yyyy}-${mm}-${dd}`;           }           return `${dd}.${mm}.${yyyy}`;         }                function formatTimeByMask(dateObj, mask) {           const hh = dateObj.getHours();           const min = String(dateObj.getMinutes()).padStart(2, '0');           if (mask === '12h') {             const period = hh >= 12 ? 'PM' : 'AM';             const h12 = hh % 12 || 12;             return `${String(h12).padStart(2, '0')}:${min} ${period}`;           }           return `${String(hh).padStart(2, '0')}:${min}`;         }                function applyDateTimeFormatting(dateMask, timeMask) {           const nodes = document.querySelectorAll('[data-datetime-iso]');           nodes.forEach((node) => {             const iso = node.getAttribute('data-datetime-iso');             if (!iso) {               return;             }             const dt = new Date(iso);             if (Number.isNaN(dt.getTime())) {               return;             }             const datePart = formatDateByMask(dt, dateMask);             const dateOnly = node.getAttribute('data-date-only') === '1';             node.textContent = dateOnly ? datePart : `${datePart} ${formatTimeByMask(dt, timeMask)}`;           });         }                function applyTheme(themeValue) {           const normalized = normalizeTheme(themeValue);           if (document.body) {             document.body.setAttribute('data-theme', normalized);           }           if (themeSelect) {             themeSelect.value = normalized;           }           try {             localStorage.setItem('tockens_theme', normalized);           } catch (err) {             // ignore storage errors           }           return normalized;         }                function readCachedTheme() {           try {             const cached = localStorage.getItem('tockens_theme');             if (cached) {               return normalizeTheme(cached);             }           } catch (err) {             // ignore storage errors           }           return null;         }                const csrfMeta = document.querySelector('meta[name="csrf-token"]');         const csrfToken = (csrfMeta && csrfMeta.content && csrfMeta.content !== 'NOTPROVIDED')           ? csrfMeta.content           : getCookie('csrftoken');                function apiFetch(url, options) {           const init = Object.assign({             credentials: 'include',             headers: {               'Content-Type': 'application/json',               'X-CSRFToken': csrfToken,               'X-Requested-With': 'XMLHttpRequest',             },           }, options || {});           if (init.body && typeof init.body !== 'string') {             init.body = JSON.stringify(init.body);           }           return fetch(url, init).then(async (response) => {             let data = null;             try {               data = await response.json();             } catch (err) {               data = null;             }             if (!response.ok) {               const detail = data && (data.detail || data.message || data.non_field_errors?.join(', '));               throw new Error(detail || 'Preferences request failed');             }             return data || {};           });         }                let preferenceId = null;                function applyPreferenceValues(pref) {           const safeTheme = applyTheme(pref.theme || 'dark');           const safeDateFormat = normalizeDateFormat(pref.date_format);           const safeTimeFormat = normalizeTimeFormat(pref.time_format);           const safeTelegramChatId = (pref.telegram_chat_id || '').toString().trim();           if (themeSelect) {             themeSelect.value = safeTheme;           }           if (dateFormatSelect) {             dateFormatSelect.value = safeDateFormat;           }           if (timeFormatSelect) {             timeFormatSelect.value = safeTimeFormat;           }           if (telegramChatInput) {             telegramChatInput.value = safeTelegramChatId;           }           applyDateTimeFormatting(safeDateFormat, safeTimeFormat);         }                async function loadPreferences() {           const cachedTheme = readCachedTheme();           if (cachedTheme) {             applyTheme(cachedTheme);           }           try {             const listData = await apiFetch('/api/user-preferences/');             const items = Array.isArray(listData) ? listData : (listData.results || []);             if (!items.length) {               applyPreferenceValues({                 theme: cachedTheme || 'dark',                 date_format: 'DD.MM.YYYY',                 time_format: '24h',               });               return;             }             preferenceId = items[0].id;             applyPreferenceValues(items[0]);           } catch (err) {             applyPreferenceValues({               theme: cachedTheme || 'dark',               date_format: 'DD.MM.YYYY',               time_format: '24h',
             });             setMessage('Не удалось загрузить настройки из профиля', true);
           }
         }                async function savePreferences() {           const payload = {             theme: normalizeTheme(themeSelect ? themeSelect.value : 'dark'),             date_format: normalizeDateFormat(dateFormatSelect ? dateFormatSelect.value : 'DD.MM.YYYY'),             time_format: normalizeTimeFormat(timeFormatSelect ? timeFormatSelect.value : '24h'),             telegram_chat_id: telegramChatInput ? telegramChatInput.value.trim() : '',           };           applyTheme(payload.theme);           setMessage('Сохраняем настройки...');                  try {             if (preferenceId) {               await apiFetch(`/api/user-preferences/${preferenceId}/`, {                 method: 'PATCH',                 body: payload,               });             } else {               const created = await apiFetch('/api/user-preferences/', {                 method: 'POST',                 body: payload,               });               preferenceId = created.id || null;             }             setMessage('Настройки сохранены');           } catch (err) {             setMessage(err.message || 'Не удалось сохранить настройки', true);
           }
         }                if (themeSelect) {           themeSelect.addEventListener('change', () => {             applyTheme(themeSelect.value);           });         }         if (saveButton) {           saveButton.addEventListener('click', () => {             savePreferences();           });         }                loadPreferences();       })();       
       ```
       
       ---
       
       ## Файл: `tokens\static\emitter\charts.js`
       
       ```js
       const chartFetchOptions = {         credentials: 'include',         headers: {           'Accept': 'application/json',           'X-Requested-With': 'XMLHttpRequest',         },       };              async function loadBaseIndex() {         const resp = await fetch('/api/emitter/base_index/', chartFetchOptions);         if (!resp.ok) {           throw new Error('Не удалось загрузить базовый индекс');         }         return resp.json();       }              async function loadLabelIndexes() {         const resp = await fetch('/api/emitter/label_indexes/', chartFetchOptions);         if (!resp.ok) {           throw new Error('Не удалось загрузить индексы лейблов');         }         return resp.json();       }              function renderBaseIndexChart(data) {         const ctx = document.getElementById('baseIndexChart');         if (!ctx || !window.Chart) {           return;         }         const labels = (data.history || []).map(point => new Date(point.timestamp).toLocaleString());         const values = (data.history || []).map(point => point.price);         new Chart(ctx, {           type: 'line',           data: {             labels: labels,             datasets: [{               label: 'Базовый индекс (цена токена)',               data: values,               borderColor: '#6c63ff',               backgroundColor: 'rgba(108,99,255,0.15)',               borderWidth: 2,               fill: true,               tension: 0.3,             }]           },           options: {             plugins: { legend: { display: true } },             scales: {               x: { ticks: { color: 'rgba(255,255,255,0.7)' } },               y: { ticks: { color: 'rgba(255,255,255,0.7)' } },             }           }         });       }              function renderLabelCharts(data) {         const container = document.getElementById('labelChartsContainer');         if (!container || !window.Chart) {           return;         }         container.innerHTML = '';         (data.labels || []).forEach(label => {           const canvas = document.createElement('canvas');           canvas.id = `label-chart-${label.label_id}`;           container.appendChild(canvas);           const labels = (label.history || []).map(point => new Date(point.timestamp).toLocaleString());           const values = (label.history || []).map(point => point.price);           new Chart(canvas, {             type: 'line',             data: {               labels: labels,               datasets: [{                 label: `Индекс лейбла: ${label.label_name}`,                 data: values,                 borderColor: '#4ce0b3',                 backgroundColor: 'rgba(76,224,179,0.15)',                 borderWidth: 2,                 fill: true,                 tension: 0.3,               }]             },             options: {               plugins: { legend: { display: true } },               scales: {                 x: { ticks: { color: 'rgba(255,255,255,0.7)' } },                 y: { ticks: { color: 'rgba(255,255,255,0.7)' } },               }             }           });         });       }       
       ```
       
       ---
       
       ## Файл: `tokens\static\emitter\dashboard.js`
       
       ```js
       (() => {         const csrfMeta = document.querySelector('meta[name="csrf-token"]');         const csrfToken = csrfMeta ? csrfMeta.content : '';                function apiFetch(url, options) {           const init = Object.assign({             credentials: 'include',             headers: {               'Content-Type': 'application/json',               'X-CSRFToken': csrfToken,               'X-Requested-With': 'XMLHttpRequest',             },           }, options || {});           if (init.body && typeof init.body !== 'string') {             init.body = JSON.stringify(init.body);           }           return fetch(url, init).then(async response => {             let data = null;             try { data = await response.json(); } catch (err) { data = null; }             if (!response.ok) {               const detail = data && (data.detail || data.message || data.non_field_errors?.join(', '));               throw new Error(detail || 'Ошибка запроса');             }             return data || {};           });         }                const stats = {           totalMinted: document.getElementById('stat-total-minted'),           available: document.getElementById('stat-available'),           basePrice: document.getElementById('stat-base-price'),           revenue: document.getElementById('stat-revenue'),           deals: document.getElementById('stat-deals'),         };                const tokensBody = document.getElementById('emitter-tokens-body');         const tokensMessage = document.getElementById('tokens-message');         const dealsBody = document.getElementById('emitter-deals-body');         const dealsMessage = document.getElementById('deals-message');         const sellTokenSelect = document.getElementById('sell-token-select');                function setMessage(node, text, isError) {           if (!node) { return; }           node.textContent = text || '';           node.style.color = isError ? 'var(--danger)' : 'var(--muted)';         }                function formatNumber(value) {           if (value === null || value === undefined) { return '—'; }           const num = Number(value);           if (Number.isNaN(num)) { return value; }           return num.toLocaleString('ru-RU', { maximumFractionDigits: 4 });         }                function formatMoney(value) {           if (value === null || value === undefined) { return '—'; }           const num = Number(value);           if (Number.isNaN(num)) { return value; }           return num.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₽';         }                let tokensCache = [];                function updateStats(tokens, dealsTotal) {           const totalMinted = tokens.reduce((sum, token) => sum + Number(token.total_minted || 0), 0);           const available = tokens.reduce((sum, token) => {             if (token.max_supply === null || token.max_supply === undefined) { return sum; }             return sum + Math.max(Number(token.max_supply) - Number(token.total_minted || 0), 0);           }, 0);           const avgBase = tokens.length ? (tokens.reduce((sum, token) => sum + Number(token.base_price || token.price || 0), 0) / tokens.length) : 0;           if (stats.totalMinted) { stats.totalMinted.textContent = formatNumber(totalMinted); }           if (stats.available) { stats.available.textContent = formatNumber(available); }           if (stats.basePrice) { stats.basePrice.textContent = formatMoney(avgBase); }           if (stats.revenue) { stats.revenue.textContent = formatMoney(dealsTotal || 0); }         }                function renderTokens(tokens) {           tokensCache = tokens;           if (!tokens.length) {             tokensBody.innerHTML = '<tr><td colspan="6">Токены ещё не созданы.</td></tr>';             if (sellTokenSelect) { sellTokenSelect.innerHTML = ''; }             updateStats([], 0);             return;           }           tokensBody.innerHTML = tokens.map(token => `             <tr>               <td><strong>${token.name}</strong><div class="meta">${token.symbol}</div></td>               <td>${token.description || '—'}</td>               <td>${formatNumber(token.total_minted)}</td>               <td>${token.max_supply === null ? '∞' : formatNumber(token.max_supply)}</td>               <td>${formatMoney(token.price || token.base_price)}</td>               <td>                 <button class="secondary-btn" data-open-sell data-token-id="${token.id}" data-token-name="${token.name}">Продать</button>               </td>             </tr>           `).join('');           if (sellTokenSelect) {             sellTokenSelect.innerHTML = tokens.map(token => `<option value="${token.id}">${token.name} (${token.symbol})</option>`).join('');           }         }                async function loadTokens() {           setMessage(tokensMessage, 'Загружаем токены...');           try {             const data = await apiFetch('/api/emitter/tokens/');             renderTokens(data.tokens || []);             setMessage(tokensMessage, '');           } catch (err) {             setMessage(tokensMessage, err.message || 'Не удалось загрузить токены', true);           }         }                function renderDeals(deals) {           if (!deals.length) {             dealsBody.innerHTML = '<tr><td colspan="6">Сделки ещё не совершались.</td></tr>';             if (stats.deals) { stats.deals.textContent = '0'; }             updateStats(tokensCache, 0);             return;           }           dealsBody.innerHTML = deals.map(deal => `             <tr>               <td>${new Date(deal.created_at).toLocaleString()}</td>               <td>${deal.token_symbol || '—'}</td>               <td>${deal.label_name || '—'}</td>               <td>${formatNumber(deal.amount)}</td>               <td>${formatMoney(deal.price_per_token)}</td>               <td>${formatMoney((deal.amount || 0) * (deal.price_per_token || 0))}</td>             </tr>           `).join('');           if (stats.deals) { stats.deals.textContent = deals.length.toString(); }         }                async function loadDeals() {           setMessage(dealsMessage, 'Загружаем сделки...');           try {             const data = await apiFetch('/api/emitter/deals/');             renderDeals(data.deals || []);             updateStats(tokensCache, data.total_volume || 0);             setMessage(dealsMessage, '');           } catch (err) {             setMessage(dealsMessage, err.message || 'Не удалось загрузить сделки', true);           }         }                const createTokenModal = document.getElementById('create-token-modal');         const createTokenBtn = document.getElementById('btn-open-create-token');         const createTokenForm = document.getElementById('create-token-form');         const createTokenMessage = document.getElementById('create-token-message');                function openModal(modal) {           if (modal) { modal.style.display = 'flex'; }         }         function closeModal(modal) {           if (modal) { modal.style.display = 'none'; }         }                document.querySelectorAll('.modal').forEach(modal => {           modal.addEventListener('click', evt => {             if (evt.target === modal) { closeModal(modal); }           });         });         document.querySelectorAll('[data-close-modal]').forEach(btn => {           btn.addEventListener('click', () => closeModal(btn.closest('.modal')));         });                if (createTokenBtn && createTokenForm) {           createTokenBtn.addEventListener('click', () => {             createTokenForm.reset();             setMessage(createTokenMessage, '');             openModal(createTokenModal);           });           createTokenForm.addEventListener('submit', async evt => {             evt.preventDefault();             const formData = new FormData(createTokenForm);             const payload = Object.fromEntries(formData.entries());             setMessage(createTokenMessage, 'Создаём токен...');             try {               await apiFetch('/api/emitter/tokens/create/', { method: 'POST', body: payload });               setMessage(createTokenMessage, 'Токен создан');               await loadTokens();               closeModal(createTokenModal);             } catch (err) {               setMessage(createTokenMessage, err.message || 'Ошибка', true);             }           });         }                const sellModal = document.getElementById('sell-modal');         const sellForm = document.getElementById('sell-form');         const sellMessage = document.getElementById('sell-message');         const openSellBtn = document.getElementById('btn-open-sell');                if (openSellBtn) {           openSellBtn.addEventListener('click', () => {             if (sellForm) { sellForm.reset(); }             setMessage(sellMessage, '');             openModal(sellModal);           });         }         if (tokensBody) {           tokensBody.addEventListener('click', evt => {             const btn = evt.target.closest('[data-open-sell]');             if (!btn || !sellForm) { return; }             sellForm.reset();             if (sellTokenSelect) {               sellTokenSelect.value = btn.dataset.tokenId || '';             }             setMessage(sellMessage, '');             openModal(sellModal);           });         }         if (sellForm) {           sellForm.addEventListener('submit', async evt => {             evt.preventDefault();             const formData = new FormData(sellForm);             const payload = Object.fromEntries(formData.entries());             setMessage(sellMessage, 'Выполняем продажу...');             try {               await apiFetch('/api/emitter/deals/', { method: 'POST', body: payload });               setMessage(sellMessage, 'Сделка создана');               await Promise.all([loadDeals(), loadTokens()]);               closeModal(sellModal);             } catch (err) {               setMessage(sellMessage, err.message || 'Ошибка', true);             }           });         }                const tabs = document.querySelectorAll('.tab-button');         const panels = document.querySelectorAll('[data-tab-panel]');         tabs.forEach(btn => {           btn.addEventListener('click', () => {             const target = btn.dataset.tab;             tabs.forEach(b => b.classList.toggle('active', b === btn));             panels.forEach(panel => panel.classList.toggle('active', panel.dataset.tabPanel === target));           });         });                async function loadBaseIndex() {           const statusNode = document.getElementById('base-index-status');           const canvas = document.getElementById('baseIndexChart');           if (!canvas || !window.Chart) { return; }           const setStatus = (text, isError) => {             if (!statusNode) { return; }             statusNode.textContent = text;             statusNode.style.color = isError ? 'var(--danger)' : 'var(--muted)';           };           setStatus('Загружаем...', false);           try {             const data = await apiFetch('/api/emitter/base_index/');             const history = data.history || [];             if (!history.length) {               setStatus('Данных для графика недостаточно', true);
               return;
             }             const ctx = canvas.getContext('2d');             new Chart(ctx, {               type: 'line',               data: {                 labels: history.map(item => new Date(item.timestamp).toLocaleString()),                 datasets: [{                   label: 'Базовый индекс',                   data: history.map(item => item.price),                   borderColor: '#ff9d6c',                   backgroundColor: 'rgba(255,157,108,0.25)',                   tension: 0.3,                   fill: true,                 }],               },               options: {                 plugins: { legend: { display: true } },                 scales: {                   x: { ticks: { color: 'rgba(255,255,255,0.6)' } },                   y: { ticks: { color: 'rgba(255,255,255,0.6)' } },                 },               },             });             setStatus('График обновлён', false);           } catch (err) {             setStatus(err.message || 'Не удалось загрузить индекс', true);           }         }                const logoutBtn = document.getElementById('emitter-logout');         if (logoutBtn) {           logoutBtn.addEventListener('click', () => {             apiFetch('/api/session/logout/', { method: 'POST' })               .finally(() => window.location.href = '/');           });         }                loadTokens().then(loadDeals);         loadBaseIndex();       })();       
       ```
       
       ---
       
       ## Файл: `tokens\static\investor\dashboard.js`
       
       ```js
       (() => {
         const csrfMeta = document.querySelector('meta[name="csrf-token"]');
         function getCookie(name) {
           const value = `; ${document.cookie}`;
           const parts = value.split(`; ${name}=`);
           if (parts.length === 2) {
             return decodeURIComponent(parts.pop().split(';').shift());
           }
           return '';
         }
         const csrfToken = (csrfMeta && csrfMeta.content && csrfMeta.content !== 'NOTPROVIDED')
           ? csrfMeta.content
           : getCookie('csrftoken');
       
         function apiFetch(url, options) {
           const init = Object.assign({
             credentials: 'include',
             headers: {
               'Content-Type': 'application/json',
               'X-CSRFToken': csrfToken,
               'X-Requested-With': 'XMLHttpRequest',
             },
           }, options || {});
           if (init.body && typeof init.body !== 'string') {
             init.body = JSON.stringify(init.body);
           }
           return fetch(url, init).then(async response => {
             let data = null;
             try { data = await response.json(); } catch (err) { data = null; }
             if (!response.ok) {
               const detail = data && (data.detail || data.message || data.non_field_errors?.join(', '));
               throw new Error(detail || 'Ошибка запроса');
             }
             return data || {};
           });
         }
       
         function setMessage(node, text, isError) {
           if (!node) { return; }
           node.textContent = text || '';
           node.style.color = isError ? 'var(--danger)' : 'var(--muted)';
         }
       
         function formatNumber(value) {
           if (value === null || value === undefined) { return '—'; }
           const num = Number(value);
           if (Number.isNaN(num)) { return value; }
           return num.toLocaleString('ru-RU', { maximumFractionDigits: 4 });
         }
       
         function formatMoney(value) {
           if (value === null || value === undefined) { return '—'; }
           const num = Number(value);
           if (Number.isNaN(num)) { return value; }
           return num.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₽';
         }
       
         const tabs = document.querySelectorAll('.tab-button');         const panels = document.querySelectorAll('[data-tab-panel]');         tabs.forEach(btn => {           btn.addEventListener('click', () => {
             const target = btn.dataset.tab;
             tabs.forEach(node => node.classList.toggle('active', node === btn));
             panels.forEach(panel => panel.classList.toggle('active', panel.dataset.tabPanel === target));           });         });                function switchTab(tabName) {           const btn = document.querySelector(`.tab-button[data-tab="${tabName}"]`);           if (btn) { btn.click(); }         }       
         const logoutBtn = document.getElementById('investor-logout');
         if (logoutBtn) {
           logoutBtn.addEventListener('click', () => {
             apiFetch('/api/session/logout/', { method: 'POST' }).finally(() => window.location.href = '/');
           });
         }
       
         const stats = {
           cash: document.getElementById('stat-cash'),
           portfolio: document.getElementById('stat-portfolio'),
           tokens: document.getElementById('stat-total-tokens'),
           avgPrice: document.getElementById('stat-avg-price'),
           roi: document.getElementById('stat-roi'),
         };
       
         const portfolioBody = document.getElementById('portfolio-body');
         const portfolioMessage = document.getElementById('portfolio-message');
         const portfolioStatus = document.getElementById('portfolio-status');
         const tokenSelect = document.getElementById('investor-token-select');
         const labelsScript = document.getElementById('investor-labels-data');
         let allLabels = labelsScript ? JSON.parse(labelsScript.textContent) : [];
         let filteredLabels = allLabels.slice();
         let selectedLabelId = null;
         const labelTableBody = document.getElementById('label-list-body');
         const labelSearchInput = document.getElementById('label-search');
         const labelSortSelect = document.getElementById('label-sort');
         const labelsMessage = document.getElementById('labels-message');
         const selectedLabelNode = document.getElementById('selected-label');
         const labelsRefreshBtn = document.getElementById('labels-refresh');
       
         function renderPortfolio(data) {
           if (!portfolioBody) { return; }
           const balances = data.balances || [];
           if (!balances.length) {
             portfolioBody.innerHTML = '<tr><td colspan="5">Портфель пуст.</td></tr>';
             setMessage(portfolioStatus, 'Нет позиций');
           } else {
             portfolioBody.innerHTML = balances.map(balance => `
               <tr>
                 <td><strong>${balance.token_name}</strong><div class="meta">${balance.token_symbol}</div></td>
                 <td>${formatNumber(balance.amount)}</td>
                 <td>${formatMoney(balance.invested_sum)}</td>
                 <td>${balance.amount ? formatMoney(balance.invested_sum / balance.amount) : '—'}</td>
                 <td></td>
               </tr>
             `).join('');
             setMessage(portfolioStatus, `Позиций: ${balances.length}`);
           }
           if (stats.cash) { stats.cash.textContent = formatMoney(data.cash_balance || 0); }
           const totalInvested = balances.reduce((sum, item) => sum + Number(item.invested_sum || 0), 0);
           const totalTokens = balances.reduce((sum, item) => sum + Number(item.amount || 0), 0);
           if (stats.portfolio) { stats.portfolio.textContent = formatMoney(totalInvested); }
           if (stats.tokens) { stats.tokens.textContent = formatNumber(totalTokens); }
           const avgPrice = totalTokens > 0 ? totalInvested / totalTokens : 0;
           if (stats.avgPrice) { stats.avgPrice.textContent = formatMoney(avgPrice); }
         }
       
         async function loadPortfolio() {
           setMessage(portfolioMessage, 'Загружаем портфель...');
           try {
             const data = await apiFetch('/api/investor/portfolio/');
             renderPortfolio(data);
             setMessage(portfolioMessage, '');
           } catch (err) {
             setMessage(portfolioMessage, err.message || 'Не удалось загрузить портфель', true);
           }
         }
       
         const labelTokensCache = {};
       
         async function loadTokensForLabel(labelId) {
           if (!tokenSelect) { return; }
           if (!labelId) {
             tokenSelect.innerHTML = '<option value="">Выберите лейбл</option>';
             return;
           }
           try {
             if (!labelTokensCache[labelId]) {
               const data = await apiFetch(`/api/investor/labels/${labelId}/tokens/`);
               labelTokensCache[labelId] = data.tokens || [];
             }
             const tokens = labelTokensCache[labelId];
             if (!tokens.length) {
               tokenSelect.innerHTML = '<option value="">Нет доступных токенов</option>';
             } else {
               tokenSelect.innerHTML = tokens.map(token => `<option value="${token.id}">${token.name} (${token.symbol})</option>`).join('');
             }
           } catch (err) {
             console.warn('tokens list error', err);
             tokenSelect.innerHTML = '<option value="">Не удалось загрузить токены</option>';
           }
         }
       
         const buyForm = document.getElementById('investor-buy-form');
         const buyMessage = document.getElementById('buy-message');
         const labelField = buyForm ? buyForm.querySelector('[name="label_id"]') : null;
         if (labelField && labelField.value) {
           selectedLabelId = Number(labelField.value);
           selectLabel(selectedLabelId, true);
           loadTokensForLabel(selectedLabelId);
         }
       
         async function loadLabels(showStatus = false) {
           if (!labelTableBody && !labelsMessage) { return; }
           if (showStatus && labelsMessage) {
             setMessage(labelsMessage, 'Обновляем список лейблов...');
           }
           try {
             const data = await apiFetch('/api/investor/labels/');
             const labels = data.labels || [];
             allLabels = labels;
             applyLabelFilters();
           } catch (err) {
             if (labelsMessage) {
               setMessage(labelsMessage, err.message || 'Не удалось обновить лейблы', true);
             }
           }
         }
       
         function renderLabelTable(items) {
           if (!labelTableBody) { return; }
           if (!items.length) {
             labelTableBody.innerHTML = '<tr><td colspan="5">Лейблы не найдены.</td></tr>';
             setMessage(labelsMessage, 'Нет доступных лейблов');
             return;
           }
           labelTableBody.innerHTML = items.map(item => `
             <tr data-label-row="${item.id}">
               <td>
                 <strong>${item.name}</strong>
                 <div class="meta">Лимит: ${formatMoney(item.sales_limit || 0)}</div>
               </td>
               <td>${formatNumber(item.popularity)}</td>
               <td>${formatNumber(item.profitability)}</td>
               <td>${formatMoney(item.cash_balance)}</td>
               <td><button class="primary-btn" data-select-label="${item.id}">Выбрать</button></td>
             </tr>
           `).join('');
           setMessage(labelsMessage, `Найдено: ${items.length}`);
           if (!selectedLabelId && items.length) {
             selectLabel(items[0].id, true);
           }
         }
       
         function applyLabelFilters() {
           if (!allLabels.length) {
             if (labelsMessage) { setMessage(labelsMessage, 'Список лейблов пуст'); }
             if (labelTableBody) { labelTableBody.innerHTML = '<tr><td colspan="5">Нет данных.</td></tr>'; }
             return;
           }
           const term = (labelSearchInput?.value || '').trim().toLowerCase();
           const sortValue = labelSortSelect ? labelSortSelect.value : 'name';
           let items = allLabels.slice();
           if (term) {
             items = items.filter(label => label.name.toLowerCase().includes(term));
           }
           items.sort((a, b) => {
             if (sortValue === 'popularity') {
               return Number(b.popularity || 0) - Number(a.popularity || 0);
             }
             if (sortValue === 'profitability') {
               return Number(b.profitability || 0) - Number(a.profitability || 0);
             }
             return a.name.localeCompare(b.name, 'ru');
           });
           filteredLabels = items;
           renderLabelTable(items);
         }
       
         function selectLabel(labelId, silent = false) {
           const label = allLabels.find(item => item.id === Number(labelId));
           if (!label || !labelField) {
             selectedLabelId = null;
             if (labelField) { labelField.value = ''; }
             if (selectedLabelNode) { selectedLabelNode.textContent = 'Not selected'; }
             loadTokensForLabel(null);
             return;
           }
           selectedLabelId = label.id;
           labelField.value = label.id;
           if (selectedLabelNode) {
             selectedLabelNode.textContent = label.name;
           }
           loadTokensForLabel(label.id);
           if (labelsMessage && !silent) {
             setMessage(labelsMessage, 'Label ' + label.name + ' selected');
           }
         }
       
         if (labelSearchInput) {
           labelSearchInput.addEventListener('input', () => applyLabelFilters());
         }
         if (labelSortSelect) {
           labelSortSelect.addEventListener('change', () => applyLabelFilters());
         }
         if (labelTableBody) {
           labelTableBody.addEventListener('click', evt => {
             const btn = evt.target.closest('[data-select-label]');
             if (!btn) { return; }
             selectLabel(btn.dataset.selectLabel);
           });
         }
         if (labelsRefreshBtn) {
           labelsRefreshBtn.addEventListener('click', () => loadLabels(true));
         }
         if (labelTableBody && allLabels.length) {
           applyLabelFilters();
         } else if (labelsMessage) {
           setMessage(labelsMessage, 'No labels to display');
         }
         loadLabels(!allLabels.length);
         window.addEventListener('storage', evt => {
           if (evt.key === 'tockens:lastLabelRegistration') {
             loadLabels(true);
           }
         });
         setInterval(() => loadLabels(false), 60000);
       
         if (buyForm) {
           buyForm.addEventListener('submit', async evt => {
             evt.preventDefault();
             const formData = new FormData(buyForm);
             const payload = {
               token_id: formData.get('token_id'),
               label_id: formData.get('label_id'),
               quantity: formData.get('quantity'),
               price: formData.get('price'),
               investment_amount: formData.get('investment_amount'),
               investment_term_days: formData.get('investment_term_days'),
               comment: formData.get('comment'),
             };
             if (!payload.label_id) {
               setMessage(buyMessage, 'Выберите лейбл перед отправкой заявки', true);
               return;
             }
             setMessage(buyMessage, 'Отправляем заявку...');
             try {
               await apiFetch('/api/investor/requests/', { method: 'POST', body: payload });
               setMessage(buyMessage, 'Запрос отправлен, ожидайте подтверждения лейбла');
               buyForm.reset();
               selectedLabelId = null;
               if (labelField) { labelField.value = ''; }
               if (selectedLabelNode) { selectedLabelNode.textContent = 'Not selected'; }
               loadTokensForLabel(null);
               await loadInvestorRequests();
             } catch (err) {
               setMessage(buyMessage, err.message || 'Ошибка', true);
             }
           });
         }
       
         const investorRequestsBody = document.getElementById('investor-requests-table');
         const investorRequestsMessage = document.getElementById('investor-requests-message');
         const investorRequestsPill = document.getElementById('investor-requests-pill');
       
         function renderInvestorRequests(requests) {
           if (!investorRequestsBody) { return; }
           if (!requests.length) {
             investorRequestsBody.innerHTML = '<tr><td colspan="6">Заявок пока нет.</td></tr>';
             if (investorRequestsPill) { investorRequestsPill.textContent = '0'; }
             return;
           }
           investorRequestsBody.innerHTML = requests.map(req => {
             const status = req.status_display || req.status;
             const action = req.status === 'APPROVED'
               ? `<button class="primary-btn" data-request-execute="${req.id}">Купить</button>`
               : '';
             return `
               <tr>
                 <td>${req.label_name || '—'}</td>
                 <td>${req.token_symbol || '—'}</td>
                 <td>${formatNumber(req.quantity)}</td>
                 <td>${formatMoney(req.price_per_unit)}</td>
                 <td><span class="pill">${status}</span></td>
                 <td>${action}</td>
               </tr>
             `;
           }).join('');
         }
       
         async function loadInvestorRequests() {
           if (!investorRequestsBody) { return; }
           setMessage(investorRequestsMessage, 'Заявки загружаются...');
           try {
             const data = await apiFetch('/api/investor/requests/list/');
             const requests = data.requests || [];
             renderInvestorRequests(requests);
             if (investorRequestsPill) {
               const pending = data.pending_new !== undefined ? data.pending_new : requests.length;
               investorRequestsPill.textContent = pending;
             }
             setMessage(investorRequestsMessage, '');
           } catch (err) {
             setMessage(investorRequestsMessage, err.message || 'Не удалось загрузить заявки', true);
           }
         }
       
         if (investorRequestsBody) {
           investorRequestsBody.addEventListener('click', evt => {
             const btn = evt.target.closest('[data-request-execute]');
             if (!btn) { return; }
             const requestId = btn.dataset.requestExecute;
             if (!requestId) { return; }
             setMessage(investorRequestsMessage, 'Подготавливаем покупку...');
             apiFetch(`/api/investor/requests/${requestId}/execute/`, { method: 'POST' })
               .then(() => {
                 setMessage(investorRequestsMessage, 'Покупка выполнена');
                 loadInvestorRequests();
                 loadPortfolio();
               })
               .catch(err => {
                 setMessage(investorRequestsMessage, err.message || 'Не удалось завершить покупку', true);
               });
           });
         }
       
         const payoutsBody = document.getElementById('payouts-body');
         const payoutsMessage = document.getElementById('payouts-message');
       
         async function loadPayouts() {
           if (!payoutsBody) { return; }
           setMessage(payoutsMessage, 'Загружаем выплаты...');
           try {
             const data = await apiFetch('/api/investor/payouts/');
             const payouts = data.payouts || [];
             if (!payouts.length) {
               payoutsBody.innerHTML = '<tr><td colspan="4">Выплаты ещё не поступали.</td></tr>';
             } else {
               payoutsBody.innerHTML = payouts.map(item => `
                 <tr>
                   <td>${new Date(item.created_at).toLocaleString()}</td>
                   <td>${item.token_symbol}</td>
                   <td>${formatMoney(item.payout_sum)}</td>
                   <td>${formatNumber(item.percent)} %</td>
                 </tr>
               `).join('');
             }
             setMessage(payoutsMessage, '');
           } catch (err) {
             setMessage(payoutsMessage, err.message || 'Не удалось загрузить выплаты', true);
           }
         }
       
         const roiBody = document.getElementById('roi-body');         const roiMessage = document.getElementById('roi-message');         const roiStatus = document.getElementById('roi-status');         const roiChartCanvas = document.getElementById('roiChart');         const roiDateFromInput = document.getElementById('roi-date-from');         const roiDateToInput = document.getElementById('roi-date-to');         const roiApplyBtn = document.getElementById('roi-apply');         const roiExportBtn = document.getElementById('roi-export');         let roiChart = null;                function buildRoiQuery() {           const params = new URLSearchParams();           if (roiDateFromInput && roiDateFromInput.value) { params.set('date_from', roiDateFromInput.value); }           if (roiDateToInput && roiDateToInput.value) { params.set('date_to', roiDateToInput.value); }           return params.toString();         }                async function loadROI() {           if (!roiBody) { return; }           setMessage(roiMessage, 'Загружаем ROI...');           try {             const query = buildRoiQuery();             const url = query ? `/api/investor/roi/?${query}` : '/api/investor/roi/';             const data = await apiFetch(url);             const items = data.roi || [];
             if (!items.length) {
               roiBody.innerHTML = '<tr><td colspan="4">Нет данных.</td></tr>';
               setMessage(roiStatus, 'Нет инвестиций');
             } else {
               roiBody.innerHTML = items.map(item => `
                 <tr>
                   <td>${item.token}</td>
                   <td>${formatMoney(item.invested_sum)}</td>
                   <td>${formatMoney(item.payout_total)}</td>
                   <td>${formatNumber(item.roi_percent)} %</td>
                 </tr>
               `).join('');
               setMessage(roiStatus, `Токенов: ${items.length}`);
             }
             if (roiChartCanvas && window.Chart) {
               if (roiChart) { roiChart.destroy(); }
               roiChart = new Chart(roiChartCanvas.getContext('2d'), {
                 type: 'bar',
                 data: {
                   labels: items.map(item => item.token),
                   datasets: [{
                     label: 'ROI %',
                     data: items.map(item => item.roi_percent),
                     backgroundColor: 'rgba(76,224,179,0.6)',
                   }],
                 },
                 options: {
                   plugins: { legend: { display: false } },
                   scales: {
                     x: { ticks: { color: 'rgba(255,255,255,0.7)' } },
                     y: { ticks: { color: 'rgba(255,255,255,0.7)' } },
                   },
                 },
               });
             }
             setMessage(roiMessage, '');
           } catch (err) {
             setMessage(roiMessage, err.message || 'Не удалось загрузить ROI', true);           }         }                if (roiApplyBtn) {           roiApplyBtn.addEventListener('click', () => loadROI());         }         if (roiExportBtn) {           roiExportBtn.addEventListener('click', () => {             const query = buildRoiQuery();             const suffix = query ? `?${query}&export=csv` : '?export=csv';             window.location.href = `/api/investor/roi/${suffix}`;           });         }       
         const historyBody = document.getElementById('history-body');
         const historyMessage = document.getElementById('history-message');
       
         function renderHistory(payouts) {
           if (!historyBody) { return; }
           if (!payouts.length) {
             historyBody.innerHTML = '<tr><td colspan="4">История пуста.</td></tr>';
             return;
           }
           historyBody.innerHTML = payouts.slice(0, 10).map(item => `
             <tr>
               <td>${new Date(item.created_at).toLocaleString()}</td>
               <td>Выплата</td>
               <td>${item.token_symbol}</td>
               <td>${formatMoney(item.payout_sum)}</td>
             </tr>
           `).join('');
         }
       
         Promise.all([loadPortfolio(), loadPayouts(), loadROI(), loadInvestorRequests()])           .then(async () => {
             try {
               const payouts = await apiFetch('/api/investor/payouts/');
               renderHistory(payouts.payouts || []);
               setMessage(historyMessage, '');
             } catch (err) {
               setMessage(historyMessage, err.message || 'Не удалось загрузить историю', true);
             }           });                document.addEventListener('keydown', evt => {           if (!(evt.altKey && evt.shiftKey)) { return; }           const key = evt.code;           const map = {             'Digit1': () => switchTab('portfolio'),             'Digit2': () => switchTab('buy'),             'Digit3': () => switchTab('payouts'),             'Digit4': () => switchTab('roi'),             'Digit5': () => switchTab('history'),             'Digit6': () => switchTab('settings'),             'KeyR': () => Promise.all([loadPortfolio(), loadPayouts(), loadROI(), loadInvestorRequests()]),             'KeyF': () => labelSearchInput && labelSearchInput.focus(),             'KeyL': () => logoutBtn && logoutBtn.click(),           };           if (!map[key]) { return; }           evt.preventDefault();           map[key]();         });       })();       
       
       ```
       
       ---
       
       ## Файл: `tokens\static\label\charts.js`
       
       ```js
       (() => {         if (!window.LabelDashboard) { return; }         const { apiFetch } = window.LabelDashboard;                const chartEl = document.getElementById('labelIndexChart');         const statusEl = document.getElementById('label-index-status');         const dateFromEl = document.getElementById('label-index-date-from');         const dateToEl = document.getElementById('label-index-date-to');         const applyBtn = document.getElementById('label-index-apply');         const exportBtn = document.getElementById('label-index-export');         if (!chartEl || !window.Chart) { return; }         let chart = null;                function setStatus(text, isError) {           if (!statusEl) { return; }           statusEl.textContent = text;           statusEl.style.color = isError ? 'var(--danger)' : 'var(--muted)';         }                function renderChart(history) {           const labels = history.map(point => new Date(point.timestamp).toLocaleString());           const values = history.map(point => point.price);           if (chart) { chart.destroy(); }           chart = new Chart(chartEl.getContext('2d'), {             type: 'line',             data: {               labels,               datasets: [{                 label: 'Индекс лейбла',                 data: values,                 borderColor: '#f962d3',                 backgroundColor: 'rgba(249,98,211,0.25)',                 fill: true,                 tension: 0.3,               }],             },             options: {               plugins: { legend: { display: true } },               scales: {                 x: { ticks: { color: 'rgba(255,255,255,0.7)' } },                 y: { ticks: { color: 'rgba(255,255,255,0.7)' } },               },             },           });         }                function buildQuery() {           const params = new URLSearchParams();           if (dateFromEl && dateFromEl.value) { params.set('date_from', dateFromEl.value); }           if (dateToEl && dateToEl.value) { params.set('date_to', dateToEl.value); }           return params.toString();         }                async function loadIndex() {           setStatus('Загружаем индекс...');           try {             const query = buildQuery();             const data = await apiFetch(query ? `/api/label/index/?${query}` : '/api/label/index/');             const history = data.history || [];             if (!history.length) {               setStatus('Недостаточно данных для графика', true);
               return;
             }             renderChart(history);             setStatus('Индекс обновлён');           } catch (err) {             setStatus(err.message || 'Не удалось загрузить индекс', true);           }         }                if (applyBtn) { applyBtn.addEventListener('click', loadIndex); }         if (exportBtn) {           exportBtn.addEventListener('click', () => {             const query = buildQuery();             const suffix = query ? `?${query}&export=csv` : '?export=csv';             window.location.href = `/api/label/index/${suffix}`;           });         }                loadIndex();       })();       
       ```
       
       ---
       
       ## Файл: `tokens\static\label\dashboard.js`
       
       ```js
       (() => {
         const csrfMeta = document.querySelector('meta[name="csrf-token"]');
         const csrfToken = csrfMeta ? csrfMeta.content : '';
       
         function apiFetch(url, options) {
           const init = Object.assign({
             credentials: 'include',
             headers: {
               'Content-Type': 'application/json',
               'X-CSRFToken': csrfToken,
               'X-Requested-With': 'XMLHttpRequest',
             },
           }, options || {});
           if (init.body && typeof init.body !== 'string') {
             init.body = JSON.stringify(init.body);
           }
           return fetch(url, init).then(async response => {
             let data = null;
             try { data = await response.json(); } catch (err) { data = null; }
             if (!response.ok) {
               const detail = data && (data.detail || data.message || data.non_field_errors?.join(', '));
               throw new Error(detail || 'Ошибка запроса');
             }
             return data || {};
           });
         }
       
         function setMessage(node, text, isError) {
           if (!node) { return; }
           node.textContent = text || '';
           node.style.color = isError ? 'var(--danger)' : 'var(--muted)';
         }
       
         function formatNumber(value) {
           if (value === null || value === undefined) { return '—'; }
           const num = Number(value);
           if (Number.isNaN(num)) { return value; }
           return num.toLocaleString('ru-RU', { maximumFractionDigits: 4 });
         }
       
         function formatMoney(value) {
           if (value === null || value === undefined) { return '—'; }
           const num = Number(value);
           if (Number.isNaN(num)) { return value; }
           return num.toLocaleString('ru-RU', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) + ' ₽';
         }
       
         const TOKEN_EVENT = 'label-token-updated';
         let currentToken = null;
         function setCurrentToken(token) {
           currentToken = token || null;
           document.dispatchEvent(new CustomEvent(TOKEN_EVENT, { detail: currentToken }));
         }
         function getCurrentToken() {
           return currentToken;
         }
       
         function openModal(modal) { if (modal) { modal.style.display = 'flex'; } }
         function closeModal(modal) { if (modal) { modal.style.display = 'none'; } }
       
         window.LabelDashboard = {
           apiFetch,
           setMessage,
           formatNumber,
           formatMoney,
           openModal,
           closeModal,
           getCurrentToken,
           tokenEventName: TOKEN_EVENT,
         };
       
         const tabs = document.querySelectorAll('.tab-button');         const panels = document.querySelectorAll('[data-tab-panel]');         tabs.forEach(btn => {           btn.addEventListener('click', () => {
             const target = btn.dataset.tab;
             tabs.forEach(node => node.classList.toggle('active', node === btn));
             panels.forEach(panel => panel.classList.toggle('active', panel.dataset.tabPanel === target));           });         });         function switchTab(tabName) {           const btn = document.querySelector(`.tab-button[data-tab="${tabName}"]`);           if (btn) { btn.click(); }         }       
         document.querySelectorAll('.modal').forEach(modal => {
           modal.addEventListener('click', evt => { if (evt.target === modal) { closeModal(modal); } });
         });
         document.querySelectorAll('[data-close-modal]').forEach(btn => {
           btn.addEventListener('click', () => closeModal(btn.closest('.modal')));
         });
       
         const logoutBtn = document.getElementById('label-logout');
         if (logoutBtn) {
           logoutBtn.addEventListener('click', () => {
             apiFetch('/api/session/logout/', { method: 'POST' }).finally(() => window.location.href = '/');
           });
         }
       
         const statMap = {
           total_tokens: document.getElementById('stat-total-tokens'),
           avg_price: document.getElementById('stat-avg-price'),
           available: document.getElementById('stat-available'),
           active_deals: document.getElementById('stat-active-deals'),
           total_spent: document.getElementById('stat-total-spent'),
           pnl: document.getElementById('stat-pnl'),
           label_index: document.getElementById('stat-label-index'),
         };
       
         function updateStats(data) {
           if (statMap.total_tokens) { statMap.total_tokens.textContent = formatNumber(data.total_tokens); }
           if (statMap.avg_price) { statMap.avg_price.textContent = formatMoney(data.avg_price); }
           if (statMap.available) { statMap.available.textContent = formatNumber(data.available); }
           if (statMap.active_deals) { statMap.active_deals.textContent = formatNumber(data.active_deals); }
           if (statMap.total_spent) { statMap.total_spent.textContent = formatMoney(data.total_spent); }
           if (statMap.pnl) { statMap.pnl.textContent = formatMoney(data.pnl); }
           if (statMap.label_index) { statMap.label_index.textContent = formatMoney(data.label_index); }
         }
       
         async function loadStats() {
           try {
             const data = await apiFetch('/api/label/stats/');
             updateStats(data);
           } catch (err) {
             console.warn('stats error', err);
           }
         }
       
         const tokensBody = document.getElementById('issuer-tokens-body');
         const tokensMessage = document.getElementById('tokens-message');
         const tokensCount = document.getElementById('tokens-count');
         const buyModal = document.getElementById('buy-modal');
         const buyForm = document.getElementById('buy-form');
         const buyMessage = document.getElementById('buy-message');
         const requestModal = document.getElementById('label-request-create-modal');         const requestForm = document.getElementById('label-request-create-form');         const requestMessage = document.getElementById('label-request-create-message');                function renderTokens(tokens) {           if (!tokensBody) { return; }           const token = tokens && tokens.length ? tokens[0] : null;           setCurrentToken(token);           if (!token) {             tokensBody.innerHTML = '<tr><td colspan="6">Нет назначенного токена.</td></tr>';             if (tokensCount) { tokensCount.textContent = 'Нет токена'; }             return;           }           const displayName = token.display_name || token.name || '';           const purchasedAmount = formatNumber(token.purchased_amount || 0);           const available = token.available === null ? '∞' : formatNumber(token.available);           const issuer = token.issuer || '';           tokensBody.innerHTML = `             <tr>               <td>                 <strong>${token.name}</strong>                 <div class="meta">${issuer}</div>               </td>               <td>                 <input type="text" data-token-name-input value="${displayName}" placeholder="Название для инвестора" style="width:100%;min-width:180px;" />               </td>               <td>${purchasedAmount}</td>               <td>${formatMoney(token.price)}</td>               <td>${available}</td>               <td>                 <button class="secondary-btn"                         data-save-token-name                         data-token-id="${token.id || ''}">Сохранить имя</button>                 <button class="primary-btn"                         data-buy-token                         data-token-id="${token.id || ''}"                         data-token-name="${token.name || ''}"                         data-token-price="${token.price || ''}">Buy</button>                 <button class="secondary-btn"
                         data-request-token
                         data-token-id="${token.id || ''}"
                         data-token-name="${token.name || ''}"
                         data-token-price="${token.price || ''}">Request</button>
               </td>
             </tr>
           `;           if (tokensCount) {             const symbol = token.symbol ? `(${token.symbol})` : '';             tokensCount.textContent = `${displayName} ${symbol}`.trim();           }         }                async function loadTokens() {           if (!tokensBody) { return; }
           setMessage(tokensMessage, 'Загружаем токены...');
           try {
             const data = await apiFetch('/api/label/tokens/');
             renderTokens(data.tokens || []);
             setMessage(tokensMessage, '');
           } catch (err) {
             setMessage(tokensMessage, err.message || 'Не удалось загрузить токены', true);
           }
         }
       
         if (tokensBody) {           tokensBody.addEventListener('click', evt => {             const saveNameBtn = evt.target.closest('[data-save-token-name]');             if (saveNameBtn) {               const row = saveNameBtn.closest('tr');               const input = row ? row.querySelector('[data-token-name-input]') : null;               const tokenDisplayName = input ? input.value.trim() : '';               setMessage(tokensMessage, 'Сохраняем название...');               apiFetch('/api/label/profile/update/', {                 method: 'POST',                 body: { token_display_name: tokenDisplayName },               })                 .then(() => {                   setMessage(tokensMessage, 'Название сохранено');                   return loadTokens();                 })                 .catch(err => {                   setMessage(tokensMessage, err.message || 'Не удалось сохранить название', true);                 });               return;             }             const buyBtn = evt.target.closest('[data-buy-token]');             if (buyBtn && buyForm) {               buyForm.reset();               buyForm.querySelector('[name="token_name"]').value = buyBtn.dataset.tokenName || '';               buyForm.querySelector('[name="price"]').value = buyBtn.dataset.tokenPrice || '';               buyForm.querySelector('[name="quantity"]').value = '';
               buyForm.querySelector('[name="comment"]').value = '';
               setMessage(buyMessage, '');
               openModal(buyModal);
               return;
             }
             const requestBtn = evt.target.closest('[data-request-token]');
             if (requestBtn && requestForm) {
               requestForm.reset();
               requestForm.querySelector('[name="token_name"]').value = requestBtn.dataset.tokenName || '';
               requestForm.querySelector('[name="price"]').value = requestBtn.dataset.tokenPrice || '';
               requestForm.querySelector('[name="quantity"]').value = '';
               requestForm.querySelector('[name="comment"]').value = '';
               setMessage(requestMessage, '');
               openModal(requestModal);
             }
           });
         }
       
         if (buyForm) {
           buyForm.addEventListener('submit', async evt => {
             evt.preventDefault();
             const token = getCurrentToken();
             if (!token) {
               setMessage(buyMessage, 'Назначьте токен перед покупкой', true);
               return;
             }
             const formData = new FormData(buyForm);
             const payload = {
               price: formData.get('price'),
               quantity: formData.get('quantity'),
               comment: formData.get('comment'),
             };
             setMessage(buyMessage, 'Покупаем токены...');
             try {
               await apiFetch('/api/label/buy/', { method: 'POST', body: payload });
               setMessage(buyMessage, 'Готово');
               await Promise.all([loadStats(), loadBalances()]);
               closeModal(buyModal);
               document.dispatchEvent(new CustomEvent('label-requests-refresh'));
             } catch (err) {
               setMessage(buyMessage, err.message || 'Ошибка', true);
             }
           });
         }
       
         if (requestForm) {
           requestForm.addEventListener('submit', async evt => {
             evt.preventDefault();
             const token = getCurrentToken();
             if (!token) {
               setMessage(requestMessage, 'Назначьте токен перед заявкой', true);
               return;
             }
             const formData = new FormData(requestForm);
             const payload = {
               price: formData.get('price'),
               quantity: formData.get('quantity'),
               comment: formData.get('comment'),
             };
             setMessage(requestMessage, 'Отправляем запрос...');
             try {
               await apiFetch('/api/label/requests/send/', { method: 'POST', body: payload });
               setMessage(requestMessage, 'Запрос отправлен');
               document.dispatchEvent(new CustomEvent('label-requests-refresh'));
               closeModal(requestModal);
             } catch (err) {
               setMessage(requestMessage, err.message || 'Ошибка', true);
             }
           });
         }
       
         const labelRequestsStatus = document.getElementById('requests-status');
         const requestsBody = document.getElementById('requests-body');
         const requestsMessage = document.getElementById('requests-table-message');
       
         function renderIssuerRequests(requests) {
           if (!requestsBody) { return; }
           if (!requests.length) {
             requestsBody.innerHTML = '<tr><td colspan="6">Пока нет запросов.</td></tr>';
             setMessage(labelRequestsStatus, 'Нет запросов');
             return;
           }
           requestsBody.innerHTML = requests.map(req => `
             <tr>
               <td>${req.token_symbol || '—'}</td>
               <td>${formatMoney(req.price_per_unit)}</td>
               <td>${formatNumber(req.quantity)}</td>
               <td>${req.processed_at ? new Date(req.processed_at).toLocaleString() : '—'}</td>
               <td><span class="pill">${req.status}</span></td>
               <td><button class="primary-btn"
                           data-request-open
                           data-request-id="${req.id}"
                           data-request-token="${req.token_symbol || ''}"
                           data-request-price="${req.price_per_unit}"
                           data-request-qty="${req.quantity}"
                           data-request-expire="${req.processed_at || ''}">
                     Открыть
                   </button></td>
             </tr>
           `).join('');
           setMessage(labelRequestsStatus, `Запросов: ${requests.length}`);
         }
       
         async function loadLabelRequests() {
           if (!requestsBody) { return; }
           setMessage(requestsMessage, 'Обновляем список запросов...');
           try {
             const data = await apiFetch('/api/label/requests/');
             renderIssuerRequests(data.requests || []);
             setMessage(requestsMessage, '');
           } catch (err) {
             setMessage(requestsMessage, err.message || 'Не удалось загрузить запросы', true);
           }
         }
       
         const modal = document.getElementById('request-modal');
         const modalToken = document.getElementById('request-token-name');
         const modalPrice = document.getElementById('request-price');
         const modalQty = document.getElementById('request-qty');
         const modalExpire = document.getElementById('request-expire');
         const modalMessage = document.getElementById('request-message');
         const acceptBtn = document.getElementById('request-accept');
         const rejectBtn = document.getElementById('request-reject');
         let currentRequest = null;
       
         function openRequestModal(req) {
           currentRequest = req;
           if (modalToken) { modalToken.textContent = req.token_symbol || '—'; }
           if (modalPrice) { modalPrice.textContent = formatMoney(req.price_per_unit); }
           if (modalQty) { modalQty.textContent = formatNumber(req.quantity); }
           if (modalExpire) { modalExpire.textContent = req.processed_at ? new Date(req.processed_at).toLocaleString() : '—'; }
           if (modalMessage) { modalMessage.textContent = ''; }
           openModal(modal);
         }
       
         if (requestsBody) {
           requestsBody.addEventListener('click', evt => {
             const btn = evt.target.closest('[data-request-open]');
             if (!btn) { return; }
             const req = {
               id: Number(btn.dataset.requestId),
               token_symbol: btn.dataset.requestToken,
               price_per_unit: Number(btn.dataset.requestPrice),
               quantity: Number(btn.dataset.requestQty),
               processed_at: btn.dataset.requestExpire || null,
             };
             openRequestModal(req);
           });
         }
       
         async function performRequestAction(action) {
           if (!currentRequest) { return; }
           setMessage(modalMessage, 'Выполняем действие...');
           try {
             await apiFetch(`/api/label/requests/${currentRequest.id}/${action}/`, { method: 'POST' });
             setMessage(modalMessage, 'Готово');
             closeModal(modal);
             loadLabelRequests();
             loadStats();
           } catch (err) {
             setMessage(modalMessage, err.message || 'Ошибка', true);
           }
         }
       
         if (acceptBtn) { acceptBtn.addEventListener('click', () => performRequestAction('accept')); }
         if (rejectBtn) { rejectBtn.addEventListener('click', () => performRequestAction('reject')); }
       
         document.addEventListener('label-requests-refresh', loadLabelRequests);
       
         const balancesBody = document.getElementById('label-balances-body');
         const balancesMessage = document.getElementById('balances-message');
         const balancesStatus = document.getElementById('balances-status');
         const sellModal = document.getElementById('label-sell-modal');
         const sellForm = document.getElementById('label-sell-form');
         const sellMessage = document.getElementById('label-sell-message');
       
         function renderBalances(balances) {
           if (!balancesBody) { return; }
           if (!balances.length) {
             balancesBody.innerHTML = '<tr><td colspan="4">Баланс пуст.</td></tr>';
             setMessage(balancesStatus, 'Нет позиций');
             return;
           }
           balancesBody.innerHTML = balances.map(balance => `
             <tr>
               <td><strong>${balance.token_name}</strong><div class="meta">${balance.token_symbol}</div></td>
               <td>${formatNumber(balance.amount)}</td>
               <td>${new Date(balance.updated_at).toLocaleString()}</td>
               <td><button class="primary-btn" data-sell-token data-token-id="${balance.token_id}" data-token-name="${balance.token_name}">Продать</button></td>
             </tr>
           `).join('');
           setMessage(balancesStatus, `Позиций: ${balances.length}`);
         }
       
         async function loadBalances() {
           if (!balancesBody) { return; }
           setMessage(balancesMessage, 'Загружаем баланс...');
           try {
             const data = await apiFetch('/api/label/balances/');
             renderBalances(data.balances || []);
             setMessage(balancesMessage, '');
           } catch (err) {
             setMessage(balancesMessage, err.message || 'Не удалось загрузить баланс', true);
           }
         }
       
         if (balancesBody) {
           balancesBody.addEventListener('click', evt => {
             const btn = evt.target.closest('[data-sell-token]');
             if (!btn || !sellForm) { return; }
             sellForm.reset();
             sellForm.querySelector('[name="token_name"]').value = btn.dataset.tokenName || '';
             setMessage(sellMessage, '');
             openModal(sellModal);
           });
         }
       
         if (sellForm) {
           sellForm.addEventListener('submit', async evt => {
             evt.preventDefault();
             const token = getCurrentToken();
             if (!token) {
               setMessage(sellMessage, 'Назначьте токен перед продажей', true);
               return;
             }
             const formData = new FormData(sellForm);
             const payload = {
               investor_id: formData.get('investor_id'),
               amount: formData.get('amount'),
               price_per_token: formData.get('price_per_token'),
               comment: formData.get('comment'),
             };
             setMessage(sellMessage, 'Создаём сделку...');
             try {
               await apiFetch('/api/label/deals/create/', { method: 'POST', body: payload });
               setMessage(sellMessage, 'Готово');
               closeModal(sellModal);
               document.dispatchEvent(new CustomEvent('label-deals-refresh'));
               await Promise.all([loadStats(), loadBalances(), loadProfit()]);
             } catch (err) {
               setMessage(sellMessage, err.message || 'Ошибка', true);
             }
           });
         }
       
         const profitBody = document.getElementById('profit-body');
         const profitMessage = document.getElementById('profit-message');
         const profitStatus = document.getElementById('profit-status');
       
         function renderProfit(items) {
           if (!profitBody) { return; }
           if (!items.length) {
             profitBody.innerHTML = '<tr><td colspan="4">Нет данных.</td></tr>';
             setMessage(profitStatus, 'Нет сделок');
             return;
           }
           profitBody.innerHTML = items.map(item => `
             <tr>
               <td>${item.token}</td>
               <td>${formatMoney(item.cost)}</td>
               <td>${formatMoney(item.revenue)}</td>
               <td>${formatMoney(item.profit)}</td>
             </tr>
           `).join('');
           setMessage(profitStatus, `Токенов: ${items.length}`);
         }
       
         async function loadProfit() {
           if (!profitBody) { return; }
           setMessage(profitMessage, 'Загружаем прибыль...');
           try {
             const data = await apiFetch('/api/label/profit/');
             renderProfit(data.profit || []);
             setMessage(profitMessage, '');
           } catch (err) {
             setMessage(profitMessage, err.message || 'Не удалось загрузить прибыль', true);
           }
         }
       
         loadStats();         loadTokens();         loadLabelRequests();         loadBalances();         loadProfit();                document.addEventListener('keydown', evt => {           if (!(evt.altKey && evt.shiftKey)) { return; }           const key = evt.code;           const map = {             'Digit1': () => switchTab('tokens'),             'Digit2': () => switchTab('balances'),             'Digit3': () => switchTab('requests'),             'Digit4': () => switchTab('deals'),             'Digit5': () => switchTab('index'),             'Digit6': () => switchTab('profit'),             'Digit7': () => switchTab('history'),             'Digit8': () => switchTab('news'),             'Digit9': () => switchTab('settings'),             'KeyR': () => Promise.all([loadStats(), loadTokens(), loadLabelRequests(), loadBalances(), loadProfit()]),             'KeyL': () => logoutBtn && logoutBtn.click(),           };           if (!map[key]) { return; }           evt.preventDefault();           map[key]();         });       })();       
       
       
       
       
       ```
       
       ---
       
       ## Файл: `tokens\static\label\deals.js`
       
       ```js
       (() => {         if (!window.LabelDashboard) { return; }         const { apiFetch, setMessage, formatMoney, formatNumber, openModal } = window.LabelDashboard;                const dealsBody = document.getElementById('deals-body');         const dealsMessage = document.getElementById('deals-message');         const exportBtn = document.getElementById('export-deals');         const detailsModal = document.getElementById('deal-details-modal');         const detailsBody = document.getElementById('deal-details-body');                if (!dealsBody) { return; }                let dealsCache = [];                function renderDeals(deals) {           if (!deals.length) {             dealsBody.innerHTML = '<tr><td colspan="7">Сделок пока нет.</td></tr>';             return;           }           dealsBody.innerHTML = deals.map(deal => `             <tr>               <td>${new Date(deal.created_at).toLocaleString()}</td>               <td>${deal.token_symbol || '—'}</td>               <td>${formatMoney(deal.price_per_token)}</td>               <td>${formatNumber(deal.amount)}</td>               <td>${formatMoney((deal.price_per_token || 0) * (deal.amount || 0))}</td>               <td>${deal.investor_name || '—'}</td>               <td><button class="secondary-btn" data-deal-id="${deal.id}">Детали</button></td>             </tr>           `).join('');         }                async function loadDeals() {           setMessage(dealsMessage, 'Загружаем сделки...');           try {             const data = await apiFetch('/api/label/deals/');             dealsCache = data.deals || [];             renderDeals(dealsCache);             setMessage(dealsMessage, '');           } catch (err) {             setMessage(dealsMessage, err.message || 'Не удалось загрузить сделки', true);           }         }                dealsBody.addEventListener('click', evt => {           const btn = evt.target.closest('[data-deal-id]');           if (!btn) { return; }           const deal = dealsCache.find(item => String(item.id) === btn.dataset.dealId);           if (!deal || !detailsBody) { return; }           detailsBody.innerHTML = `             <p><strong>Токен:</strong> ${deal.token_symbol}</p>             <p><strong>Количество:</strong> ${formatNumber(deal.amount)}</p>             <p><strong>Цена:</strong> ${formatMoney(deal.price_per_token)}</p>             <p><strong>Инвестор:</strong> ${deal.investor_name || '—'}</p>             <p><strong>Дата:</strong> ${new Date(deal.created_at).toLocaleString()}</p>           `;           openModal(detailsModal);         });                if (exportBtn) {           exportBtn.addEventListener('click', () => {             window.location.href = '/api/label/deals/export/';           });         }                document.addEventListener('label-deals-refresh', loadDeals);                loadDeals();       })();       
       ```
       
       ---
       
       ## Файл: `tokens\static\label\history.js`
       
       ```js
       (() => {         if (!window.LabelDashboard) { return; }         const { apiFetch, setMessage, formatMoney } = window.LabelDashboard;                const historyBody = document.getElementById('history-body');         const historyMessage = document.getElementById('history-message');                if (!historyBody) { return; }                function renderHistory(entries) {           if (!entries.length) {             historyBody.innerHTML = '<tr><td colspan="4">История пуста.</td></tr>';             return;           }           historyBody.innerHTML = entries.map(item => `             <tr>               <td>${new Date(item.timestamp).toLocaleString()}</td>               <td>${item.event_type}</td>               <td>${item.description}</td>               <td>${item.amount === null ? '—' : formatMoney(item.amount)}</td>             </tr>           `).join('');         }                async function loadHistory() {           setMessage(historyMessage, 'Загружаем историю...');           try {             const data = await apiFetch('/api/label/history/');             renderHistory(data.history || []);             setMessage(historyMessage, '');           } catch (err) {             setMessage(historyMessage, err.message || 'Ошибка загрузки истории', true);           }         }                loadHistory();       })();       
       ```
       
       ---
       
       ## Файл: `tokens\static\label\news.js`
       
       ```js
       (() => {         if (!window.LabelDashboard) { return; }         const { apiFetch, setMessage } = window.LabelDashboard;                const newsList = document.getElementById('news-list');         const refreshBtn = document.getElementById('refresh-news');         const newsMessage = document.getElementById('news-message');                if (!newsList) { return; }                function renderNews(items) {           if (!items.length) {             newsList.innerHTML = '<p>Новостей пока нет.</p>';             return;           }           newsList.innerHTML = items.map(item => `             <article class="stat-card" style="padding:16px;margin-bottom:12px;">               <h4 style="margin:0 0 4px;">${item.title}</h4>               <p class="meta" style="margin:0 0 8px;">${new Date(item.created_at).toLocaleString()}</p>               <p style="margin:0;">${item.message}</p>             </article>           `).join('');         }                async function loadNews() {           setMessage(newsMessage, 'Загружаем новости...');           try {             const data = await apiFetch('/api/label/news/');             renderNews(data.news || []);             setMessage(newsMessage, '');           } catch (err) {             setMessage(newsMessage, err.message || 'Не удалось загрузить новости', true);           }         }                loadNews();         if (refreshBtn) {           refreshBtn.addEventListener('click', loadNews);         }       })();       
       ```
       
       ---
       
       ## Файл: `tokens\static\label\requests.js`
       
       ```js
       (() => {
         if (!window.LabelDashboard) { return; }
         const {
           apiFetch,
           setMessage,
           openModal,
           closeModal,
           formatMoney,
           formatNumber,
           getCurrentToken,
           tokenEventName,
         } = window.LabelDashboard;
       
         const initialIssuerData = document.getElementById('label-initial-issuer-requests');
         const initialInvestorData = document.getElementById('label-initial-investor-requests');
         const initialDemandData = document.getElementById('label-initial-demand');
       
         const requestsBody = document.getElementById('requests-body');
         const requestsStatus = document.getElementById('requests-status');
         const requestsWaitingStatus = document.getElementById('requests-waiting-status');
         const requestsMessage = document.getElementById('requests-table-message');
       
         const investorBody = document.getElementById('investor-requests-body');
         const investorStatus = document.getElementById('investor-requests-status');
         const investorMessage = document.getElementById('investor-requests-message');
       
         const demandInfo = document.getElementById('demand-recommendation');
         const refreshDemandBtn = document.getElementById('refresh-demand');
       
         const demandModalTrigger = document.getElementById('open-topup-modal');
         const topupModal = document.getElementById('label-topup-modal');
         const topupForm = document.getElementById('label-topup-form');
         const topupMessage = document.getElementById('topup-message');
         const topupTokenName = topupForm ? topupForm.querySelector('#topup-token-name') : null;
         const topupRecommendedInput = document.getElementById('topup-recommended');
         const topupQuantityInput = topupForm ? topupForm.querySelector('[name="quantity"]') : null;
         const topupPriceInput = topupForm ? topupForm.querySelector('[name="price"]') : null;
       
         const requestModal = document.getElementById('request-modal');
         const requestToken = document.getElementById('request-token-name');
         const requestPrice = document.getElementById('request-price');
         const requestQty = document.getElementById('request-qty');
         const requestStatus = document.getElementById('request-status');
         const requestMessage = document.getElementById('request-message');
         const requestPayBtn = document.getElementById('request-pay');
         const requestCancelBtn = document.getElementById('request-cancel');
         const requestMethodSelect = document.getElementById('request-method');
         const requestReferenceInput = document.getElementById('request-reference');
         const requestPaymentFields = document.getElementById('request-payment-fields');
       
         let currentIssuerRequest = null;
         let demandTokens = [];
       
         function bootstrap() {
           try {
             if (initialIssuerData) {
               const payload = JSON.parse(initialIssuerData.textContent);
               renderIssuerRequests(payload || []);
             }
             if (initialInvestorData) {
               const payload = JSON.parse(initialInvestorData.textContent);
               renderInvestorRequests(payload || []);
             }
             if (initialDemandData) {
               const payload = JSON.parse(initialDemandData.textContent || '{}');
               renderDemandInfo(payload || {});
             }
           } catch (err) {
             console.warn('bootstrap error', err);
           }
         }
         const setPillValue = (node, text) => { if (node) { node.textContent = text; } };
       
         function renderIssuerRequests(requests) {
           if (!requestsBody) { return; }
           if (!requests.length) {
             requestsBody.innerHTML = '<tr><td colspan="5">Заявок пока нет.</td></tr>';
             setPillValue(requestsStatus, '0');
             setPillValue(requestsWaitingStatus, '0');
             return;
           }
           requestsBody.innerHTML = requests.map(req => {
             const status = req.status_display || req.status;
             const buttonAttrs = `data-request-open data-request-id="${req.id}" data-request-token="${req.token_symbol || ''}" data-request-price="${req.price_per_unit}" data-request-qty="${req.quantity}" data-request-status="${status}" data-request-state="${req.status || ''}" data-can-pay="${req.can_pay ? '1' : ''}" data-can-cancel="${req.can_cancel ? '1' : ''}"`;
             const actions = [];
             if (req.can_pay) {
               actions.push(`<button class="primary-btn" ${buttonAttrs} data-request-action="pay">Оплатить</button>`);
             }
             if (req.can_cancel) {
               actions.push(`<button class="secondary-btn" ${buttonAttrs} data-request-action="cancel">Отменить</button>`);
             }
             if (!actions.length) {
               actions.push('<span class="meta">Нет действий</span>');
             }
             return `
               <tr>
                 <td>${req.token_symbol || '—'}</td>
                 <td>${formatMoney(req.price_per_unit)}</td>
                 <td>${formatNumber(req.quantity)}</td>
                 <td><span class="pill">${status}</span></td>
                 <td>${actions.join(' ')}</td>
               </tr>
             `;
           }).join('');
           const newCount = requests.filter(r => r.status === 'NEW').length;
           const waitingCount = requests.filter(r => r.status === 'WAIT_PAYMENT').length;
           setPillValue(requestsStatus, `${newCount}`);
           setPillValue(requestsWaitingStatus, `${waitingCount}`);
         }
       
         async function loadLabelRequests() {
           if (!requestsBody) { return; }
           setMessage(requestsMessage, 'Обновляем заявки...');
           try {
             const data = await apiFetch('/api/label/requests/');
             renderIssuerRequests(data.requests || []);
             setMessage(requestsMessage, '');
           } catch (err) {
             setMessage(requestsMessage, err.message || 'Не удалось загрузить заявки', true);
           }
         }
       
         
       
       
       function renderInvestorRequests(requests) {
           if (!investorBody) { return; }
           if (!requests.length) {
             investorBody.innerHTML = '<tr><td colspan="6">No investor requests yet.</td></tr>';
             setPillValue(investorStatus, '0');
             return;
           }
           investorBody.innerHTML = requests.map(req => {
             const status = req.status_display || req.status;
             const actions = [];
             if (req.status === 'NEW') {
               const disabled = req.can_approve ? '' : 'disabled';
               const title = !req.can_approve && req.reason ? `title="${req.reason}"` : '';
               actions.push(`<button class="primary-btn" data-investor-action="approve" data-request-id="${req.id}" ${disabled} ${title}>Approve</button>`);
             }
             if (['NEW', 'APPROVED'].includes(req.status)) {
               actions.push(`<button class="secondary-btn" data-investor-action="reject" data-request-id="${req.id}">Reject</button>`);
             }
             const reasonRow = (!req.can_approve && req.reason)
               ? `<div class="meta" style="margin-top:6px;color:var(--danger);font-size:12px;">${req.reason}</div>`
               : '';
             return `
               <tr>
                 <td>${req.investor_name || '-'}</td>
                 <td>${req.token_symbol || '-'}</td>
                 <td>${formatMoney(req.price_per_unit)}</td>
                 <td>${formatNumber(req.quantity)}</td>
                 <td><span class="pill">${status}</span>${reasonRow}</td>
                 <td>${actions.join(' ') || '-'}</td>
               </tr>
             `;
           }).join('');
           setPillValue(investorStatus, `${requests.filter(r => r.status === 'NEW').length}`);
         }
       
         async function performInvestorRequestAction(id, action) {
           setMessage(investorMessage, 'Сохраняем...');
           try {
             await apiFetch(`/api/label/investor_requests/${id}/${action}/`, { method: 'POST' });
             setMessage(investorMessage, 'Готово');
             loadInvestorRequests();
             document.dispatchEvent(new CustomEvent('label-requests-refresh'));
           } catch (err) {
             setMessage(investorMessage, err.message || 'Ошибка выполнения действия', true);
           }
         }
       
         function renderDemandInfo(data) {
           if (!demandInfo) { return; }
           demandTokens = data.tokens || [];
           const tokenDemand = demandTokens[0] || null;
           const pending = data.pending_requests || 0;
           if (!tokenDemand) {
             demandInfo.innerHTML = '<p>Данных о спросе пока нет. Назначьте токен и соберите заявки от инвесторов, чтобы получить рекомендации.</p>';
           } else {
             demandInfo.innerHTML = `
               <p>Заявок от инвесторов: ${pending}</p>
               <table class="mini-table">
                 <thead><tr><th>Токен</th><th>Спрос</th><th>На руках</th><th>Рекомендация</th></tr></thead>
                 <tbody>
                   <tr>
                     <td>${tokenDemand.token_symbol || tokenDemand.token_name || '\u2014'}</td>
                     <td>${formatNumber(tokenDemand.pending_quantity)}</td>
                     <td>${formatNumber(tokenDemand.available_quantity)}</td>
                     <td>${formatNumber(tokenDemand.recommended_quantity)}</td>
                   </tr>
                 </tbody>
               </table>
             `;
           }
           updateTopupTokenFields(tokenDemand);
         }
       
         function updateTopupTokenFields(tokenDemand) {
           const token = getCurrentToken();
           if (topupTokenName) {
             topupTokenName.value = token ? `${token.name} (${token.symbol || ''})` : 'Не назначен';
           }
           if (topupRecommendedInput) {
             topupRecommendedInput.value = tokenDemand ? formatNumber(tokenDemand.recommended_quantity) : '';
           }
           if (topupQuantityInput && tokenDemand && Number(tokenDemand.recommended_quantity) > 0) {
             topupQuantityInput.value = tokenDemand.recommended_quantity;
           }
         }
       
         async function loadDemandRecommendation() {
           if (!demandInfo) { return; }
           demandInfo.classList.add('loading');
           try {
             const data = await apiFetch('/api/label/demand/recommendation/');
             renderDemandInfo(data);
           } catch (err) {
             demandInfo.innerHTML = `<p class="error">${err.message || 'Не удалось получить рекомендации'}</p>`;
           } finally {
             demandInfo.classList.remove('loading');
           }
         }
       
         if (requestsBody) {
           requestsBody.addEventListener('click', evt => {
             const btn = evt.target.closest('[data-request-open]');
             if (!btn) { return; }
           const req = {
             id: Number(btn.dataset.requestId),
             token_symbol: btn.dataset.requestToken,
             price_per_unit: Number(btn.dataset.requestPrice),
             quantity: Number(btn.dataset.requestQty),
             status_display: btn.dataset.requestStatus || '',
             can_pay: btn.dataset.canPay === '1',
             can_cancel: btn.dataset.canCancel === '1',
           };
             openIssuerRequestModal(req);
           });
         }
       
         if (requestPayBtn) {           requestPayBtn.addEventListener('click', () => performIssuerRequestAction('pay'));         }         if (requestCancelBtn) {           requestCancelBtn.addEventListener('click', () => performIssuerRequestAction('cancel'));         }         if (requestMethodSelect) {           requestMethodSelect.addEventListener('change', () => {             if (requestMessage) { setMessage(requestMessage, ''); }           });         }       
         if (investorBody) {
           investorBody.addEventListener('click', evt => {
             const btn = evt.target.closest('[data-investor-action]');
             if (!btn || btn.disabled) { return; }
             const id = btn.dataset.requestId;
             const action = btn.dataset.investorAction;
             if (id && action) {
               performInvestorRequestAction(id, action);
             }
           });
         }
       
         if (refreshDemandBtn) {
           refreshDemandBtn.addEventListener('click', () => loadDemandRecommendation());
         }
       
         if (demandModalTrigger && topupModal) {
           demandModalTrigger.addEventListener('click', () => {
             if (topupMessage) { setMessage(topupMessage, ''); }
             if (!demandTokens.length) {
               loadDemandRecommendation().then(() => openModal(topupModal));
             } else {
               openModal(topupModal);
             }
           });
         }
       
         if (topupForm) {           topupForm.addEventListener('submit', async evt => {             evt.preventDefault();             const token = getCurrentToken();             if (!token) {               setMessage(topupMessage, 'Select a token before topping up', true);               return;             }             const formData = new FormData(topupForm);
             const price = Number(formData.get('price'));
             const quantity = Number(formData.get('quantity'));
             if (!price || !quantity || price <= 0 || quantity <= 0) {
               setMessage(topupMessage, 'Price and quantity must be greater than zero', true);
               return;
             }
             const total = price * quantity;
             setMessage(topupMessage, 'Depositing dollars to the wallet...');
             try {
               await apiFetch('/api/label/wallet/deposit/', { method: 'POST', body: { amount: total } });
               setMessage(topupMessage, 'Wallet replenished, sending request...');
               await apiFetch('/api/label/requests/send/', {
                 method: 'POST',
                 body: {
                   price: formData.get('price'),
                   quantity: formData.get('quantity'),
                   comment: formData.get('comment'),
                 },
               });
               setMessage(topupMessage, 'Request submitted');
               closeModal(topupModal);
               topupForm.reset();
               loadLabelRequests();
             } catch (err) {
               setMessage(topupMessage, err.message || 'Top-up failed', true);
             }           });         }         function openIssuerRequestModal(req) {           currentIssuerRequest = req;           if (!requestModal) { return; }           if (requestToken) { requestToken.textContent = req.token_symbol || '-'; }           if (requestPrice) { requestPrice.textContent = formatMoney(req.price_per_unit); }           if (requestQty) { requestQty.textContent = formatNumber(req.quantity); }           if (requestStatus) { requestStatus.textContent = req.status_display || req.status || '-'; }           if (requestMessage) { setMessage(requestMessage, ''); }           if (requestMethodSelect) { requestMethodSelect.value = ''; }           if (requestReferenceInput) { requestReferenceInput.value = ''; }           if (requestPaymentFields) {             requestPaymentFields.style.display = req.can_pay ? 'grid' : 'none';           }           if (requestPayBtn) { requestPayBtn.disabled = !req.can_pay; }           if (requestCancelBtn) { requestCancelBtn.disabled = !req.can_cancel; }           openModal(requestModal);         }                async function performIssuerRequestAction(action) {           if (!currentIssuerRequest) { return; }           const payload = {};           if (action === 'pay') {             const method = requestMethodSelect ? requestMethodSelect.value : '';             if (!method) {               setMessage(requestMessage, 'Укажите способ оплаты', true);               return;             }             payload.payment_method = method;             if (requestReferenceInput) {               payload.payment_reference = requestReferenceInput.value || '';             }           }           setMessage(requestMessage, 'Обрабатываем запрос...');           try {             await apiFetch(`/api/label/requests/${currentIssuerRequest.id}/${action}/`, { method: 'POST', body: payload });             setMessage(requestMessage, action === 'pay' ? 'Оплата подтверждена' : 'Запрос обновлён');             closeModal(requestModal);             loadLabelRequests();             loadInvestorRequests();           } catch (err) {             setMessage(requestMessage, err.message || 'Не удалось выполнить действие', true);           }           currentIssuerRequest = null;         }         document.addEventListener(tokenEventName || 'label-token-updated', () => {           const tokenDemand = demandTokens[0] || null;           updateTopupTokenFields(tokenDemand);         });       
         document.addEventListener('label-requests-refresh', () => {
           loadLabelRequests();
           loadInvestorRequests();
         });
       
         loadLabelRequests();
         loadInvestorRequests();
         if (!initialDemandData) {
           loadDemandRecommendation();
         }
         bootstrap();
       })();
       
       
       
       ```
       
       ---
       
       ## Файл: `tokens\static\label\settings.js`
       
       ```js
       (() => {         if (!window.LabelDashboard) { return; }         const { apiFetch, setMessage } = window.LabelDashboard;                const settingsForm = document.getElementById('label-settings-form');         const settingsMessage = document.getElementById('settings-message');                if (!settingsForm) { return; }                settingsForm.addEventListener('submit', async evt => {           evt.preventDefault();           const formData = new FormData(settingsForm);           const payload = Object.fromEntries(formData.entries());           setMessage(settingsMessage, 'Сохраняем профиль...');           try {             await apiFetch('/api/label/profile/update/', { method: 'POST', body: payload });             setMessage(settingsMessage, 'Профиль обновлён');           } catch (err) {             setMessage(settingsMessage, err.message || 'Не удалось обновить профиль', true);           }         });       })();       
       ```
       
       ---
       
       ## Файл: `tokens\templates\emitter\dashboard.html`
       
       ```html
       {% load static %}       <!doctype html>       <html lang="ru">       <head>         <meta charset="utf-8">         <title>Панель эмитента {{ issuer.name }}</title>         <meta name="viewport" content="width=device-width,initial-scale=1">         <meta name="csrf-token" content="{{ csrf_token }}">         <link rel="preconnect" href="https://fonts.googleapis.com">         <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>         <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">         <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.6/dist/chart.umd.min.js" defer></script>         <style>           :root{--bg:#030712;--panel:#0f172a;--soft:#142041;--txt:#f8fafc;--muted:rgba(248,250,252,.65);--accent:#60a5fa;--accent2:#c084fc;--danger:#f87171;--success:#34d399;--line:rgba(255,255,255,.14);--main-shadow:0 24px 48px rgba(0,0,0,.45)}           body[data-theme="light"]{--bg:#eef3ff;--panel:#ffffff;--soft:#f4f7ff;--txt:#0f172a;--muted:rgba(15,23,42,.62);--accent:#2563eb;--accent2:#0ea5e9;--danger:#dc2626;--success:#059669;--line:rgba(15,23,42,.16);--main-shadow:0 16px 34px rgba(15,23,42,.18)}           *{box-sizing:border-box}           body{margin:0;font-family:"Inter",sans-serif;background:linear-gradient(135deg,rgba(96,165,250,.22),transparent 45%),linear-gradient(210deg,rgba(192,132,252,.18),transparent 55%),var(--bg);color:var(--txt);min-height:100vh;padding-bottom:64px}           header{padding:28px clamp(16px,6vw,92px) 12px;display:flex;flex-wrap:wrap;gap:16px;justify-content:space-between;align-items:flex-start}           h1{margin:0;font-size:clamp(26px,4vw,42px)}           .muted{color:var(--muted);font-size:14px}           .controls{display:flex;flex-wrap:wrap;gap:12px}           button{border:none;border-radius:999px;padding:10px 18px;font-weight:600;cursor:pointer;background:#e2e8f0;color:#0f172a}           button.primary{background:linear-gradient(120deg,var(--accent),var(--accent2));color:#fff}           button.ghost{background:transparent;border:1px solid var(--line);color:var(--txt)}           button.danger{background:var(--danger);color:#fff}           button:disabled{opacity:.5;cursor:not-allowed}           .controls input{border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.04);color:var(--txt);padding:8px 10px}           .contact-chip{display:flex;align-items:center;gap:6px;padding:8px 16px;border-radius:999px;border:1px solid var(--line);background:rgba(127,127,127,.10);color:var(--muted);font-size:13px}           .contact-chip a{color:var(--txt);font-weight:600;text-decoration:none}           .grid{padding:0 clamp(16px,6vw,92px);display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:16px}           .metric{background:var(--panel);border:1px solid var(--line);border-radius:24px;padding:18px}           .metric h4{margin:0;font-size:12px;letter-spacing:.08em;color:var(--muted)}           .metric p{margin:10px 0 0;font-size:28px;font-weight:600}           main{margin:32px clamp(16px,6vw,92px);background:var(--panel);border-radius:32px;border:1px solid var(--line);padding:26px;box-shadow:var(--main-shadow)}           .tabs{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:20px}           .tabs button{background:rgba(127,127,127,.14);color:var(--muted);border:none}           .tabs button.active{background:linear-gradient(120deg,var(--accent),var(--accent2));color:#fff}           .panel{display:none}           .panel.active{display:block}           table{width:100%;border-collapse:collapse;font-size:14px}           th,td{padding:10px;border-bottom:1px solid var(--line);text-align:left}           th{text-transform:uppercase;font-size:11px;letter-spacing:.08em;color:var(--muted)}           .status{border-radius:999px;padding:4px 10px;font-size:12px;text-transform:uppercase}           .status.active{background:rgba(52,211,153,.16);color:var(--success)}           .status.paused{background:rgba(248,113,113,.16);color:var(--danger)}           .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:16px}           .card{background:var(--soft);border-radius:20px;padding:18px;border:1px solid var(--line)}           .timeline{display:flex;flex-direction:column;gap:12px}           .timeline article{border-bottom:1px solid var(--line);padding-bottom:10px}           .modal{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;z-index:40;padding:20px}           .modal.active{display:flex}           .modal-box{background:var(--panel);border-radius:24px;padding:20px;width:min(540px,92vw);border:1px solid var(--line)}           form{display:flex;flex-direction:column;gap:12px}           label{font-size:12px;text-transform:uppercase;letter-spacing:.06em;color:var(--muted);display:flex;flex-direction:column;gap:6px}           input,select,textarea{border-radius:14px;border:1px solid var(--line);background:rgba(255,255,255,.04);color:var(--txt);padding:9px 10px;font-family:inherit;font-size:14px}           body[data-theme="dark"] select option{background:#0f172a;color:#f8fafc}           body[data-theme="light"] select option{background:#ffffff;color:#0f172a}           textarea{min-height:90px}           .toast-box{position:fixed;top:20px;right:20px;display:flex;flex-direction:column;gap:10px;z-index:60}           .toast{min-width:220px;background:var(--panel);border-left:4px solid var(--accent);padding:10px 14px;border-radius:14px;box-shadow:0 18px 28px rgba(0,0,0,.45)}           .toast.error{border-color:var(--danger)}           @media (max-width:1200px){             main{margin:24px clamp(16px,5vw,48px);padding:22px}             .grid{padding:0 clamp(16px,5vw,48px)}           }           @media (max-width:900px){             header{padding:20px 16px 8px}             .tabs{gap:8px}             .tabs button{padding:8px 14px;font-size:13px}             th,td{padding:8px;font-size:13px}             .cards{grid-template-columns:1fr}           }           @media (max-width:640px){             .controls{width:100%}             .controls button{width:100%}             main{margin:16px;padding:16px;border-radius:20px}             .metric p{font-size:22px}             .toast-box{left:10px;right:10px}             .toast{min-width:auto}           }         </style>       </head>       <body data-theme="dark">         <header>           <div>             <h1>Панель эмитента — {{ issuer.name }}</h1>             <p class="muted">Последнее обновление:
               <span
                 data-datetime-iso="{{ summary.last_update|date:'c' }}"                 data-date-only="0"               >{{ summary.last_update|date:"d.m.Y H:i" }}</span>             </p>           </div>           <div class="contact-chip">             <span>Почта эмитента:</span>             <a href="mailto:{{ contact_email }}">{{ contact_email }}</a>           </div>           <div class="controls">             <button class="ghost" data-modal-open="modal-emission">Управление эмиссией</button>             <button class="primary" data-modal-open="modal-create-token">Создать токен</button>             <button class="danger" id="btn-logout">Выйти</button>           </div>         </header>                <section class="grid">           <article class="metric"><h4>Выпущено всего</h4><p>{{ summary.total_minted|default:0 }}</p><span class="muted">Доступно: {{ summary.available_supply|default:"-" }}</span></article>           <article class="metric"><h4>Базовая цена</h4><p>${{ summary.price|default:0 }}</p><span class="muted">Активных лейблов: {{ summary.active_labels|default:0 }}</span></article>           <article class="metric"><h4>Выручка</h4><p>${{ summary.revenue|default:0 }}</p><span class="muted">Последняя эмиссия: {{ summary.last_issue|date:"d.m.Y" }}</span></article>           <article class="metric"><h4>ID Эмитента</h4><p>{{ issuer.id }}</p><span class="muted">Роль подтверждена</span></article>         </section>                <main>           <div class="tabs">             <button class="active" data-tab="tokens">Токены</button>             <button data-tab="requests">Запросы лейблов</button>             <button data-tab="deals">Сделки</button>             <button data-tab="limits">Лейблы и лимиты</button>             <button data-tab="emissions">История эмиссий</button>             <button data-tab="monitoring">Мониторинг</button>             <button data-tab="news">Новости</button>             <button data-tab="settings">Настройки</button>           </div>                  <section class="panel active" data-panel="tokens">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Все токены</h2>               <button class="ghost" data-modal-open="modal-create-token">Новый токен</button>             </div>             <table>               <thead><tr><th>Название</th><th>Символ</th><th>Цена</th><th>Выпущено</th><th>Макс</th><th>Статус</th><th></th></tr></thead>               <tbody>                 {% for token in tokens %}                 <tr>                   <td><strong>{{ token.name }}</strong><br><span class="muted">{{ token.description|default:"-" }}</span></td>                   <td>{{ token.symbol }}</td><td>${{ token.price|default:0 }}</td>                   <td>{{ token.supply|default:0 }}</td><td>{{ token.max_supply|default:"∞" }}</td>                   <td><span class="status {% if token.is_active %}active{% else %}paused{% endif %}">{% if token.is_active %}Активен{% else %}Пауза{% endif %}</span></td>                   <td><button class="ghost js-edit-token"                               data-id="{{ token.id }}"                               data-name="{{ token.name|escapejs }}"                               data-price="{{ token.price }}"                               data-max="{{ token.max_supply }}"                               data-description="{{ token.description|default_if_none:''|escapejs }}"                               data-active="{{ token.is_active|yesno:'1,0' }}">Редактировать</button></td>                 </tr>                 {% empty %}<tr><td colspan="7">Нет токенов</td></tr>{% endfor %}               </tbody>             </table>           </section>                  <section class="panel" data-panel="requests">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Запросы лейблов</h2>               <button class="ghost" data-modal-open="modal-request">Создать запрос</button>             </div>
             <h3>На выпуск токенов</h3>
             <table>
               <thead><tr><th>Лейбл</th><th>Токен</th><th>Количество</th><th>Цена</th><th>Статус</th><th></th></tr></thead>               <tbody>                 {% for request in token_requests %}                 <tr>                   <td>{{ request.label.name|default:"-" }}</td>                   <td>{{ request.token_name }} ({{ request.symbol }})</td>                   <td>{{ request.quantity }}</td>                   <td>${{ request.price }}</td>                   <td>{{ request.get_status_display }}</td>                   <td class="controls">                     <button class="ghost js-token-request" data-id="{{ request.id }}" data-action="approve">Одобрить</button>                     <button class="ghost js-token-request" data-id="{{ request.id }}" data-action="reject">Отклонить</button>                     <button class="ghost js-token-request" data-id="{{ request.id }}" data-action="fulfill">Завершить</button>                   </td>                 </tr>                 {% empty %}<tr><td colspan="6">Нет заявок на выпуск</td></tr>{% endfor %}               </tbody>             </table>                    <h3 style="margin-top:26px">На покупку токенов</h3>             <table>               <thead><tr><th>Лейбл</th><th>Токен</th><th>Количество</th><th>Цена</th><th>Статус</th><th></th></tr></thead>               <tbody>                 {% for order in orders %}                 <tr>                   <td>{{ order.label }}</td><td>{{ order.token }}</td><td>{{ order.quantity }}</td><td>${{ order.price }}</td><td>{{ order.status }}</td>                   <td class="controls">                     <button class="ghost js-label-request" data-id="{{ order.id }}" data-action="approve">Одобрить</button>                     <button class="ghost js-label-request" data-id="{{ order.id }}" data-action="reject">Отклонить</button>                     <button class="ghost js-partial" data-id="{{ order.id }}" data-quantity="{{ order.quantity }}" data-price="{{ order.price }}">Частично</button>                   </td>                 </tr>                 {% empty %}<tr><td colspan="6">Нет заявок</td></tr>{% endfor %}               </tbody>             </table>           </section>                  <section class="panel" data-panel="deals">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Сделки</h2>               <button class="primary" data-modal-open="modal-deal">Новая сделка</button>             </div>             <div class="cards">               <article class="card">                 <h3>Последние заявки</h3>                 <div class="timeline">                   {% for order in orders %}                   <article><strong>{{ order.label }}</strong><span class="muted">{{ order.quantity }} × ${{ order.price }} — {{ order.status }}</span></article>                   {% empty %}<p class="muted">Пока нет данных</p>{% endfor %}                 </div>               </article>               <article class="card">                 <h3>Контроль спроса</h3>                 <p>Активных лейблов: {{ summary.active_labels|default:0 }}</p>                 <p>Свободный объём: {{ summary.available_supply|default:"-" }}</p>                 <p>Средний чек: {% if orders %}${{ orders.0.price }}{% else %}—{% endif %}</p>               </article>             </div>           </section>                  <section class="panel" data-panel="limits">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Лейблы и лимиты</h2>
               <button class="ghost" data-modal-open="modal-limit">Настроить лимит</button>
             </div>             <div class="cards">               {% for label in labels_summary %}               <article class="card">                 <h3>{{ label.name }}</h3>                 <p class="muted">Контакт {{ label.contact }}</p>                 <p>Куплено: {{ label.quantity }}</p>                 <p>Лимит: {{ label.limit|default:"—" }}</p>                 <p>Рейтинг: {{ label.rating|default:"-" }}</p>                 <button class="ghost" data-modal-open="modal-limit" data-label-id="{{ label.id }}" data-label-limit="{{ label.limit|default_if_none:'' }}">Изменить</button>               </article>               {% empty %}<p class="muted">Нет лейблов</p>{% endfor %}             </div>           </section>                  <section class="panel" data-panel="emissions">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>История эмиссий</h2>               <button class="ghost" id="btn-export">Экспорт CSV</button>             </div>             <table id="emissions-table">               <thead><tr><th>Дата</th><th>Токен</th><th>Объем</th><th>Комментарий</th></tr></thead>               <tbody>                 {% for emission in emissions %}                 <tr><td>{{ emission.date|date:"d.m.Y H:i" }}</td><td>{{ emission.token }}</td><td>{{ emission.quantity }}</td><td>{{ emission.comment }}</td></tr>                 {% empty %}<tr><td colspan="4">Нет эмиссий</td></tr>{% endfor %}               </tbody>             </table>           </section>                  <section class="panel" data-panel="monitoring">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Мониторинг</h2>               <button class="ghost" data-modal-open="modal-emission">Правила эмиссии</button>             </div>             <div class="controls" style="margin-bottom:12px">               <input type="date" id="analytics-date-from">               <input type="date" id="analytics-date-to">               <button class="ghost" id="btn-analytics-apply">Применить период</button>               <button class="ghost" id="btn-analytics-export">Экспорт аналитики CSV</button>             </div>             <div class="cards">               <article class="card" style="grid-column:span 2"><canvas id="chart-demand" height="160"></canvas></article>               <article class="card">                 <h3>Аналитика</h3>                 <p>График отображает динамику спроса. Используйте данные для прогнозирования новых выпусков и лимитов.</p>
               </article>
             </div>           </section>                  <section class="panel" data-panel="news">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Новости</h2>               <button class="primary" data-modal-open="modal-announcement">Новое объявление</button>             </div>             <div class="timeline">               {% for entry in news_feed %}               <article><strong>{{ entry.title }}</strong><p>{{ entry.text }}</p><span class="muted">{{ entry.timestamp|date:"d.m.Y H:i" }}</span></article>               {% empty %}<p class="muted">Новостей нет</p>{% endfor %}             </div>           </section>                  <section class="panel" data-panel="settings">             <h2>Настройки</h2>
             <p class="muted">Выйдите из панели, чтобы завершить сессию. Все кнопки вызывают DRF эндпоинты.</p>
             <div class="controls" style="align-items:end;margin-bottom:12px">               <label style="min-width:220px">Тема интерфейса                 <select id="theme-select">                   <option value="light">Светлая</option>                   <option value="dark">Тёмная</option>                 </select>               </label>               <label style="min-width:220px">Формат даты                 <select id="date-format-select">                   <option value="DD.MM.YYYY">DD.MM.YYYY</option>                   <option value="YYYY-MM-DD">YYYY-MM-DD</option>                 </select>               </label>               <label style="min-width:220px">Формат времени                 <select id="time-format-select">                   <option value="24h">24-hour (23:59)</option>                   <option value="12h">12-hour (11:59 PM)</option>                 </select>               </label>               <label style="min-width:220px">Telegram chat ID                 <input id="telegram-chat-id" type="text" placeholder="Например: 123456789">               </label>               <div class="muted" style="min-width:320px">                 Восстановление пароля только через Telegram-бота @GraphBotGleb_bot: POST /api/auth/reset_password/ с telegram_chat_id.               </div>               <button type="button" class="ghost" id="theme-save-btn">Сохранить настройки</button>             </div>             <div class="muted" id="theme-message" style="margin-bottom:16px"></div>             <div class="card" style="max-width:680px;margin-bottom:14px">               <h3 style="margin-top:0">Горячие клавиши</h3>               <p class="muted">Используйте с зажатым <strong>Alt + Shift</strong>:</p>               <table>                 <tbody>                   <tr><td><strong>1..8</strong></td><td>Переход по вкладкам</td></tr>                   <tr><td><strong>N</strong></td><td>Открыть форму создания токена</td></tr>                   <tr><td><strong>E</strong></td><td>Экспорт истории эмиссий в CSV</td></tr>                   <tr><td><strong>L</strong></td><td>Выход из аккаунта</td></tr>                 </tbody>               </table>             </div>             <button class="danger" id="btn-logout-secondary">Выйти</button>           </section>         </main>                {% comment %} Модальные окна {% endcomment %}         <div class="modal" id="modal-create-token">           <div class="modal-box">             <h3>Создать токен</h3>             <form id="form-create-token">               <label>Название<input name="name" required></label>               <label>Символ<input name="symbol" maxlength="20" required></label>               <label>Макс. объем<input type="number" step="0.00000001" name="max_supply"></label>               <label>Начальная цена<input type="number" step="0.00000001" name="base_price" required></label>               <label>Начальная эмиссия<input type="number" step="0.00000001" name="initial_amount"></label>               <label>Описание<textarea name="description"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Создать</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-edit-token">           <div class="modal-box">
             <h3>Редактирование токена</h3>
             <form id="form-edit-token">
               <input type="hidden" name="token_id">               <label>Название<input name="name" required></label>               <label>Цена<input type="number" step="0.00000001" name="price" required></label>               <label>Макс. объем<input type="number" step="0.00000001" name="max_supply"></label>               <label>Статус<select name="is_active"><option value="true">Активен</option><option value="false">Пауза</option></select></label>               <label>Описание<textarea name="description"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Сохранить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-request">           <div class="modal-box">
             <h3>Создать запрос</h3>
             <form id="form-request">
               <label>Токен<select name="token_id" required><option value="">Выберите</option>{% for token in tokens %}<option value="{{ token.id }}">{{ token.name }} ({{ token.symbol }})</option>{% endfor %}</select></label>               <label>Лейбл<select name="label_id" required><option value="">Выберите</option>{% for label in labels %}<option value="{{ label.id }}">{{ label.name }}</option>{% endfor %}</select></label>               <label>Количество<input type="number" step="0.00000001" name="amount" required></label>               <label>Цена<input type="number" step="0.00000001" name="price_per_token" required></label>               <label>Комментарий<textarea name="comment"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Отправить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-deal">           <div class="modal-box">             <h3>Новая сделка</h3>             <form id="form-deal">               <label>Токен<select name="token_id" required><option value="">Выберите</option>{% for token in tokens %}<option value="{{ token.id }}">{{ token.name }} ({{ token.symbol }})</option>{% endfor %}</select></label>               <label>Лейбл<select name="label_id" required><option value="">Выберите</option>{% for label in labels %}<option value="{{ label.id }}">{{ label.name }}</option>{% endfor %}</select></label>               <label>Количество<input type="number" name="amount" step="0.00000001" required></label>               <label>Цена<input type="number" name="price_per_token" step="0.00000001" required></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Провести</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-limit">           <div class="modal-box">             <h3>Лимит лейбла</h3>             <form id="form-limit">               <label>Лейбл<select name="label_id" required><option value="">Выберите</option>{% for label in labels %}<option value="{{ label.id }}">{{ label.name }}</option>{% endfor %}</select></label>               <label>Лимит<input type="number" step="0.00000001" name="sales_limit" required></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Сохранить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-announcement">           <div class="modal-box">
             <h3>Новое объявление</h3>
             <form id="form-announcement">
               <label>Заголовок<input name="title" required></label>               <label>Текст<textarea name="message" required></textarea></label>               <label>Аудитория<select name="audience"><option value="all">Все</option><option value="labels">Лейблы</option><option value="investors">Инвесторы</option></select></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Опубликовать</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-emission">           <div class="modal-box">             <h3>Правила эмиссии</h3>             <form id="form-emission">               <label>Токен<select name="token_id" required><option value="">Выберите</option>{% for token in tokens %}<option value="{{ token.id }}">{{ token.name }} ({{ token.symbol }})</option>{% endfor %}</select></label>               <label>Макс. объем<input type="number" step="0.00000001" name="max_supply"></label>               <label>Ежедневный лимит<input type="number" step="0.00000001" name="daily_limit"></label>               <label>Базовая цена<input type="number" step="0.00000001" name="base_price"></label>               <label>Мин. цена<input type="number" step="0.00000001" name="min_price"></label>               <label>Комментарий<textarea name="comment"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Закрыть</button><button class="primary">Сохранить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-partial">           <div class="modal-box">
             <h3>Частичное одобрение</h3>
             <form id="form-partial">
               <input type="hidden" name="order_id">               <label>Количество<input type="number" step="0.00000001" name="quantity" required></label>               <label>Цена<input type="number" step="0.00000001" name="price" required></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Применить</button></div>             </form>           </div>         </div>                <div class="toast-box" id="toasts"></div>                <script>           document.addEventListener('DOMContentLoaded', () => {             const csrf = document.querySelector('meta[name="csrf-token"]').content;             const tabs = document.querySelectorAll('.tabs button');             const panels = document.querySelectorAll('.panel');             tabs.forEach(btn => btn.addEventListener('click', () => {               tabs.forEach(b => b.classList.toggle('active', b === btn));               panels.forEach(panel => panel.classList.toggle('active', panel.dataset.panel === btn.dataset.tab));             }));             const switchTab = (tab) => {               const btn = document.querySelector(`.tabs button[data-tab="${tab}"]`);               if (btn) { btn.click(); }             };                    const openModal = id => document.getElementById(id)?.classList.add('active');             const closeModal = modal => modal.classList.remove('active');             document.querySelectorAll('[data-modal-open]').forEach(btn => btn.addEventListener('click', () => {               if (btn.dataset.labelId) {                 const form = document.getElementById('form-limit');                 form.label_id.value = btn.dataset.labelId;                 form.sales_limit.value = btn.dataset.labelLimit || '';               }               openModal(btn.dataset.modalOpen);             }));             document.querySelectorAll('[data-modal-close]').forEach(btn => btn.addEventListener('click', () => closeModal(btn.closest('.modal'))));             document.querySelectorAll('.modal').forEach(modal => modal.addEventListener('click', e => {               if (e.target === modal) closeModal(modal);             }));                    const toastBox = document.getElementById('toasts');             const notify = (msg, type='success') => {               const el = document.createElement('div');               el.className = `toast ${type}`;               el.textContent = msg;               toastBox.appendChild(el);               setTimeout(() => el.remove(), 4000);             };             const api = async (url, method='GET', body) => {               const res = await fetch(url, {                 method,                 headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },                 body: body ? JSON.stringify(body) : undefined,               });               const data = await res.json().catch(() => ({}));               if (!res.ok) throw new Error(data.detail || 'Ошибка запроса');               return data;             };                    document.getElementById('form-create-token').addEventListener('submit', async e => {               e.preventDefault();               try {                 await api('/api/emitter/tokens/create/', 'POST', Object.fromEntries(new FormData(e.target)));                 notify('Токен создан'); location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.querySelectorAll('.js-edit-token').forEach(btn => btn.addEventListener('click', () => {               const form = document.getElementById('form-edit-token');               form.token_id.value = btn.dataset.id;               form.name.value = btn.dataset.name;               form.price.value = btn.dataset.price || '';               form.max_supply.value = btn.dataset.max || '';               form.description.value = btn.dataset.description || '';               form.is_active.value = btn.dataset.active === '1' ? 'true' : 'false';               openModal('modal-edit-token');             }));             document.getElementById('form-edit-token').addEventListener('submit', async e => {               e.preventDefault();               const form = e.target;               const payload = {                 name: form.name.value,                 price: form.price.value,                 max_supply: form.max_supply.value || null,                 description: form.description.value,                 is_active: form.is_active.value === 'true',               };               try {                 await api(`/api/tokens/${form.token_id.value}/`, 'PATCH', payload);                 notify('Токен обновлен'); location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-request').addEventListener('submit', async e => {               e.preventDefault();               try {                 await api('/api/emitter/deals/create/', 'POST', Object.fromEntries(new FormData(e.target)));                 notify('Запрос создан');               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-deal').addEventListener('submit', async e => {               e.preventDefault();               try {                 await api('/api/emitter/deals/', 'POST', Object.fromEntries(new FormData(e.target)));                 notify('Сделка проведена'); location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-limit').addEventListener('submit', async e => {               e.preventDefault();               const payload = Object.fromEntries(new FormData(e.target));               try {                 await api(`/api/labels/${payload.label_id}/`, 'PATCH', { sales_limit: payload.sales_limit });                 notify('Лимит сохранен'); location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-announcement').addEventListener('submit', async e => {               e.preventDefault();               try {                 await api('/api/announcements/', 'POST', Object.fromEntries(new FormData(e.target)));                 notify('Объявление опубликовано'); location.reload();
               } catch (err) { notify(err.message, 'error'); }
             });                    document.getElementById('form-emission').addEventListener('submit', async e => {               e.preventDefault();               const payload = Object.fromEntries(new FormData(e.target));               const { token_id, ...rest } = payload;               try {                 await api(`/api/tokens/${token_id}/`, 'PATCH', rest);                 notify('Настройки сохранены');               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-partial').addEventListener('submit', async e => {               e.preventDefault();               const payload = Object.fromEntries(new FormData(e.target));               try {                 await api(`/api/orders/${payload.order_id}/`, 'PATCH', {                   quantity: payload.quantity,                   price_per_unit: payload.price,                 });                 await api(`/api/emitter/label_requests/${payload.order_id}/approve/`, 'POST');                 notify('Заявка частично одобрена'); location.reload();               } catch (err) { notify(err.message, 'error'); }             });             document.querySelectorAll('.js-partial').forEach(btn => btn.addEventListener('click', () => {               const form = document.getElementById('form-partial');               form.order_id.value = btn.dataset.id;               form.quantity.value = btn.dataset.quantity;               form.price.value = btn.dataset.price;               openModal('modal-partial');             }));                    document.querySelectorAll('.js-token-request').forEach(btn => btn.addEventListener('click', async () => {               try {                 await api(`/api/token-requests/${btn.dataset.id}/${btn.dataset.action}/`, 'POST');                 notify('Статус обновлен'); location.reload();               } catch (err) { notify(err.message, 'error'); }             }));             document.querySelectorAll('.js-label-request').forEach(btn => btn.addEventListener('click', async () => {               try {                 await api(`/api/emitter/label_requests/${btn.dataset.id}/${btn.dataset.action}/`, 'POST');                 notify('Заявка обновлена'); location.reload();               } catch (err) { notify(err.message, 'error'); }             }));                    const logout = async () => {               try { await api('/api/session/logout/', 'POST'); } catch (_) {}               localStorage.removeItem('tockens_access');               location.href = '/';             };             document.getElementById('btn-logout').addEventListener('click', logout);             document.getElementById('btn-logout-secondary').addEventListener('click', logout);                    document.getElementById('btn-export').addEventListener('click', () => {               const rows = Array.from(document.querySelectorAll('#emissions-table tr')).map(tr =>                 Array.from(tr.children).map(td => `"${td.innerText.replace(/"/g,'""')}"`).join(',')               ).join('\n');               const blob = new Blob([rows], { type: 'text/csv;charset=utf-8;' });               const url = URL.createObjectURL(blob);               const link = document.createElement('a');               link.href = url; link.download = `emissions_${Date.now()}.csv`; link.click(); URL.revokeObjectURL(url);             });             document.addEventListener('keydown', evt => {               if (!(evt.altKey && evt.shiftKey)) { return; }               const key = evt.code;               const map = {                 'Digit1': () => switchTab('tokens'),                 'Digit2': () => switchTab('requests'),                 'Digit3': () => switchTab('deals'),                 'Digit4': () => switchTab('limits'),                 'Digit5': () => switchTab('emissions'),                 'Digit6': () => switchTab('monitoring'),                 'Digit7': () => switchTab('news'),                 'Digit8': () => switchTab('settings'),                 'KeyN': () => document.querySelector('[data-modal-open="modal-create-token"]')?.click(),                 'KeyE': () => document.getElementById('btn-export')?.click(),                 'KeyL': () => document.getElementById('btn-logout')?.click(),               };               if (!map[key]) { return; }               evt.preventDefault();               map[key]();             });                    const analyticsDateFrom = document.getElementById('analytics-date-from');             const analyticsDateTo = document.getElementById('analytics-date-to');             const analyticsApplyBtn = document.getElementById('btn-analytics-apply');             const analyticsExportBtn = document.getElementById('btn-analytics-export');             const demandCanvas = document.getElementById('chart-demand');             let demandChart = null;             const buildAnalyticsQuery = () => {               const params = new URLSearchParams();               if (analyticsDateFrom && analyticsDateFrom.value) params.set('date_from', analyticsDateFrom.value);               if (analyticsDateTo && analyticsDateTo.value) params.set('date_to', analyticsDateTo.value);               return params.toString();             };             const renderDemandChart = (labels, values) => {               if (!demandCanvas || !window.Chart) return;               if (demandChart) demandChart.destroy();               demandChart = new Chart(demandCanvas, {                 type: 'line',                 data: { labels, datasets:[{ data: values, borderColor:'#60a5fa', backgroundColor:'rgba(96,165,250,.15)', fill:true, tension:.35 }] },                 options: { plugins:{legend:{display:false}}, scales:{x:{ticks:{color:'#94a3b8'},grid:{color:'rgba(148,163,184,.2)'}},y:{ticks:{color:'#94a3b8'},grid:{color:'rgba(148,163,184,.1)'}}}}               });             };             const loadAnalyticsChart = async () => {               try {                 const query = buildAnalyticsQuery();                 const data = await api(query ? `/api/emitter/base_index/?${query}` : '/api/emitter/base_index/');                 const labels = (data.history || []).map(p => new Date(p.timestamp).toLocaleDateString('ru-RU'));                 const values = (data.history || []).map(p => p.price);                 renderDemandChart(labels, values);               } catch (err) {                 notify(err.message || 'Не удалось обновить аналитику', 'error');
               }
             };             if (analyticsApplyBtn) analyticsApplyBtn.addEventListener('click', loadAnalyticsChart);             if (analyticsExportBtn) analyticsExportBtn.addEventListener('click', () => {               const query = buildAnalyticsQuery();               const suffix = query ? `?${query}&export=csv` : '?export=csv';               window.location.href = `/api/emitter/base_index/${suffix}`;             });             loadAnalyticsChart();           });         </script>         <script src="{% static 'common/theme_preferences.js' %}"></script>
       </body>       </html>       
       
       
       
       
       
       
       
       ```
       
       ---
       
       ## Файл: `tokens\templates\investor\dashboard.html`
       
       ```html
       {% load static %}
       <!doctype html>
       <html lang="ru">
       <head>
         <meta charset="utf-8">
         <title>Панель инвестора · {{ investor.name }}</title>
         <meta name="viewport" content="width=device-width,initial-scale=1">
         <meta name="csrf-token" content="{{ csrf_token }}">
         <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">
         <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.6/dist/chart.umd.min.js"></script>
         <style>
           :root {             --bg: #020612;             --panel: #0c122f;             --panel-soft: #151c46;             --text: #f5f8ff;             --muted: rgba(255,255,255,0.68);             --accent: #6c63ff;             --accent-alt: #4ce0b3;             --danger: #dc2626;             --line: rgba(255,255,255,0.14);             --main-shadow: 0 30px 45px rgba(2,6,18,0.65);           }           body[data-theme="light"] {             --bg: #eef2ff;             --panel: #ffffff;             --panel-soft: #f5f7ff;             --text: #0f172a;             --muted: rgba(15,23,42,0.64);             --accent: #2563eb;             --accent-alt: #0ea5e9;             --danger: #dc2626;             --line: rgba(15,23,42,0.16);             --main-shadow: 0 16px 34px rgba(15,23,42,0.18);           }           * { box-sizing: border-box; }
           body {
             margin: 0;
             font-family: 'Poppins', sans-serif;
             background: radial-gradient(circle at 15% 20%, rgba(108,99,255,.25), transparent 45%),
                         radial-gradient(circle at 80% 0, rgba(76,224,179,.2), transparent 45%),
                         var(--bg);
             color: var(--text);
             min-height: 100vh;
           }
           header {
             padding: 32px clamp(16px,5vw,64px) 0;
             display: flex;
             flex-wrap: wrap;
             align-items: center;
             justify-content: space-between;
             gap: 14px;
           }
           header h1 { margin: 0; font-size: clamp(28px,4vw,44px); }
           header .meta { color: var(--muted); }
           .stats-grid {
             margin: 24px clamp(16px,5vw,64px);
             display: grid;
             grid-template-columns: repeat(auto-fit,minmax(220px,1fr));
             gap: 16px;
           }
           .stat-card {             background: var(--panel);             border-radius: 22px;             padding: 20px;             border: 1px solid var(--line);           }           .stat-card h3 {
             margin: 0 0 6px;
             text-transform: uppercase;
             letter-spacing: 0.12em;
             color: var(--muted);
             font-size: 13px;
           }
           .stat-value { font-size: 30px; font-weight: 600; }
           .panel {             margin: 0 clamp(16px,5vw,64px) 60px;             background: var(--panel);             border-radius: 30px;             padding: 30px;             border: 1px solid var(--line);             box-shadow: var(--main-shadow);           }           .tab-buttons {
             display: flex;
             flex-wrap: wrap;
             gap: 12px;
             margin-bottom: 20px;
           }
           .tab-button {             border-radius: 999px;             border: 1px solid var(--line);             background: rgba(127,127,127,0.12);             color: var(--muted);             padding: 10px 20px;             font-weight: 600;             cursor: pointer;             transition: all .15s ease;           }
           .tab-button.active {
             background: linear-gradient(120deg, var(--accent), var(--accent-alt));
             color: #fff;
             border-color: transparent;
           }
           .tab-panel { display: none; }
           .tab-panel.active { display: block; }
           table {
             width: 100%;
             border-collapse: collapse;
             font-size: 14px;
           }
           thead th {
             text-transform: uppercase;
             letter-spacing: 0.08em;
             color: var(--muted);             font-size: 12px;             padding: 12px 8px;             border-bottom: 1px solid var(--line);           }           tbody td {             padding: 12px 8px;             border-bottom: 1px solid var(--line);           }           .primary-btn,
           .secondary-btn {
             border: none;
             border-radius: 16px;
             padding: 10px 18px;
             font-weight: 600;
             cursor: pointer;
           }
           .primary-btn {             background: linear-gradient(120deg, var(--accent), var(--accent-alt));             color: white;           }           .secondary-btn {             background: rgba(127,127,127,0.16);             color: var(--text);           }           .contact-chip {             display: flex;             align-items: center;             gap: 6px;             padding: 8px 16px;             border-radius: 999px;             border: 1px solid var(--line);             background: rgba(127,127,127,0.10);             color: var(--muted);             font-size: 13px;           }           .contact-chip a {             color: var(--text);             font-weight: 600;             text-decoration: none;           }           .filters {
             display: flex;
             flex-wrap: wrap;
             gap: 12px;
             margin-bottom: 12px;
           }
           .filters input,           .filters select {             border-radius: 14px;             border: 1px solid var(--line);             background: rgba(127,127,127,0.08);             color: var(--text);             padding: 10px 14px;             min-width: 180px;           }           .info-card {             border-radius: 18px;             border: 1px solid var(--line);             background: var(--panel-soft);             padding: 14px;             margin-bottom: 16px;             font-size: 14px;             color: var(--muted);           }
           .labels-actions {
             display: flex;
             flex-direction: column;
             gap: 6px;
             font-size: 13px;
             color: var(--muted);
           }
           .form-grid {
             display: grid;
             grid-template-columns: repeat(auto-fit,minmax(220px,1fr));
             gap: 12px;
             margin-top: 16px;
           }
           .form-grid label {
             display: flex;
             flex-direction: column;
             gap: 4px;
             font-size: 13px;
             color: var(--muted);
           }
           .form-grid input,           .form-grid select,           .form-grid textarea {             border-radius: 14px;             border: 1px solid var(--line);             background: rgba(127,127,127,0.08);             color: var(--text);             font-size: 14px;             padding: 10px;           }           body[data-theme="dark"] select option { background: #0f172a; color: #f8fafc; }           body[data-theme="light"] select option { background: #ffffff; color: #0f172a; }           .message { margin-top: 6px; min-height: 18px; font-size: 13px; }
           #roiChart {             width: 100%;             min-height: 260px;           }           @media (max-width:1200px) {             .panel { margin: 0 clamp(16px,4vw,40px) 40px; padding: 24px; }           }           @media (max-width:900px) {             header { padding: 20px 16px 0; }             .stats-grid { margin: 16px; }             .tab-button { padding: 8px 14px; font-size: 13px; }             thead th, tbody td { padding: 8px 6px; font-size: 13px; }           }           @media (max-width:640px) {             .panel { margin: 0 10px 24px; padding: 14px; border-radius: 18px; }             .stats-grid { grid-template-columns: 1fr; }             .filters { flex-direction: column; }             .filters input, .filters select, .primary-btn, .secondary-btn { width: 100%; }           }         </style>       </head>
       <body data-theme="dark">         <header>
           <div>
             <p class="meta">Панель инвестора</p>
             <h1>{{ investor.name }}</h1>
           </div>
           <div class="meta">Баланс: <strong id="stat-cash">{{ investor.cash_balance }}</strong> ₽</div>
           <div class="contact-chip">             <span>Почта эмитента:</span>             <a href="mailto:{{ contact_email }}">{{ contact_email }}</a>           </div>           <button class="secondary-btn" id="investor-logout">Выйти</button>         </header>       
         <section class="stats-grid">
           <article class="stat-card"><h3>Стоимость портфеля</h3><p class="stat-value" id="stat-portfolio">0 ₽</p></article>
           <article class="stat-card"><h3>Токенов в портфеле</h3><p class="stat-value" id="stat-total-tokens">0</p></article>
           <article class="stat-card"><h3>Ср. цена входа</h3><p class="stat-value" id="stat-avg-price">0 ₽</p></article>
           <article class="stat-card"><h3>Доход (ROI)</h3><p class="stat-value" id="stat-roi">0 %</p></article>
         </section>
       
         <main class="panel">
           <div class="tab-buttons">
             <button class="tab-button active" data-tab="portfolio">Портфель</button>
             <button class="tab-button" data-tab="buy">Покупка</button>
             <button class="tab-button" data-tab="payouts">Выплаты</button>
             <button class="tab-button" data-tab="roi">ROI</button>
             <button class="tab-button" data-tab="history">История</button>
             <button class="tab-button" data-tab="settings">Настройки</button>
           </div>
       
           <section class="tab-panel active" data-tab-panel="portfolio">
             <div class="section-title">
               <h3>Текущие позиции</h3>
               <div class="pill" id="portfolio-status">Загружаем...</div>
             </div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Токен</th><th>Количество</th><th>Инвестировано</th><th>Цена входа</th><th></th></tr>
                 </thead>
                 <tbody id="portfolio-body">
                   <tr><td colspan="5">Данные загружаются...</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="portfolio-message"></div>
           </section>
       
       
           <section class="tab-panel" data-tab-panel="buy">
             <div class="section-title"><h3>Выберите лейбл</h3></div>
             <div class="filters">
               <input type="search" id="label-search" placeholder="Поиск по названию">
               <select id="label-sort">
                 <option value="name">По алфавиту</option>
                 <option value="popularity">По популярности</option>
                 <option value="profitability">По доходности</option>
               </select>
             </div>
             <div class="table-card">
               <table>
                 <thead>                   <tr><th>Лейбл</th><th>Популярность</th><th>Доходность</th><th>Баланс</th><th></th></tr>                 </thead>
                 <tbody id="label-list-body">
                   <tr><td colspan="5">Загрузка списка...</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="labels-message"></div>
       
             <div class="section-title"><h3>Отправить заявку</h3></div>
             <div class="info-card labels-actions">               <strong>Выбранный лейбл:</strong>               <span id="selected-label">Не выбран</span>               <strong>Токен лейбла:</strong>               <span id="selected-label-token">Не назначен</span>               <button type="button" class="secondary-btn" id="labels-refresh">Обновить</button>             </div>             <form id="investor-buy-form" class="form-grid">               <input type="hidden" name="label_id" required>               <label>Токен                 <input type="text" id="investor-token-name" readonly>               </label>               <label>Количество токенов
                 <input type="number" name="quantity" min="0" step="0.0001" required>
               </label>
               <label>Цена, ₽
                 <input type="number" name="price" min="0" step="0.0001" required>
               </label>
               <label>Сумма инвестиций, ₽
                 <input type="number" name="investment_amount" min="0" step="0.01">
               </label>
               <label>Срок (дней)
                 <input type="number" name="investment_term_days" min="1" step="1">
               </label>
               <label class="wide">Комментарий
                 <textarea name="comment" rows="2" placeholder="Желаемая стратегия, дополнительные условия"></textarea>
               </label>
               <button class="primary-btn" type="submit">Отправить запрос</button>
             </form>
             <div class="message" id="buy-message"></div>
       
             <div class="section-title">
               <h3>Мои заявки</h3>
               <div class="pill" id="investor-requests-pill">—</div>
             </div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Лейбл</th><th>Токен</th><th>Количество</th><th>Цена</th><th>Статус</th><th></th></tr>
                 </thead>
                 <tbody id="investor-requests-table">
                   <tr><td colspan="6">Заявок пока нет.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="investor-requests-message"></div>
           </section>
       
       
           <section class="tab-panel" data-tab-panel="payouts">
             <div class="section-title"><h3>Выплаты</h3></div>
             <div class="table-card">
               <table>
                 <thead><tr><th>Дата</th><th>Токен</th><th>Сумма</th><th>Процент</th></tr></thead>
                 <tbody id="payouts-body">
                   <tr><td colspan="4">Нет выплат.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="payouts-message"></div>
           </section>
       
           <section class="tab-panel" data-tab-panel="roi">             <div class="section-title">               <h3>ROI по токенам</h3>               <div class="pill" id="roi-status">Загружаем...</div>             </div>             <div class="filters" style="margin-bottom: 10px;">               <input type="date" id="roi-date-from" />               <input type="date" id="roi-date-to" />               <button type="button" class="secondary-btn" id="roi-apply">Применить период</button>               <button type="button" class="secondary-btn" id="roi-export">Экспорт CSV</button>             </div>             <canvas id="roiChart"></canvas>             <div class="table-card" style="margin-top:20px;">
               <table>
                 <thead><tr><th>Токен</th><th>Инвестировано</th><th>Выплачено</th><th>ROI</th></tr></thead>
                 <tbody id="roi-body">
                   <tr><td colspan="4">Нет данных.</td></tr>
                 </tbody>
               </table>
             </div>
           </section>
       
           <section class="tab-panel" data-tab-panel="history">
             <div class="section-title"><h3>История операций</h3></div>
             <div class="table-card">
               <table>
                 <thead><tr><th>Дата</th><th>Тип</th><th>Описание</th><th>Сумма</th></tr></thead>
                 <tbody id="history-body">
                   <tr><td colspan="4">История появится здесь.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="history-message"></div>
           </section>           <section class="tab-panel" data-tab-panel="settings">             <div class="section-title"><h3>Настройки интерфейса</h3></div>             <div class="form-grid">               <label>Тема                 <select id="theme-select">                   <option value="light">Светлая</option>                   <option value="dark">Тёмная</option>                 </select>               </label>               <label>Формат даты                 <select id="date-format-select">                   <option value="DD.MM.YYYY">DD.MM.YYYY</option>                   <option value="YYYY-MM-DD">YYYY-MM-DD</option>                 </select>               </label>               <label>Формат времени                 <select id="time-format-select">                   <option value="24h">24-hour (23:59)</option>                   <option value="12h">12-hour (11:59 PM)</option>                 </select>               </label>               <label>Telegram chat ID                 <input id="telegram-chat-id" type="text" placeholder="Например: 123456789">               </label>               <div class="meta">                 Восстановление пароля только через Telegram-бота @GraphBotGleb_bot: POST /api/auth/reset_password/ с telegram_chat_id.               </div>               <div style="display:flex;align-items:end;gap:8px">                 <button class="secondary-btn" type="button" id="theme-save-btn">Сохранить настройки</button>               </div>             </div>             <div class="message" id="theme-message"></div>             <div class="info-card" style="margin-top:10px">               <h4 style="margin:0 0 8px">Горячие клавиши</h4>               <p class="meta">Используйте с зажатым <strong>Alt + Shift</strong>:</p>               <table>                 <tbody>                   <tr><td><strong>1..6</strong></td><td>Переход по вкладкам</td></tr>                   <tr><td><strong>R</strong></td><td>Обновить портфель, выплаты, ROI и заявки</td></tr>                   <tr><td><strong>F</strong></td><td>Фокус на поле поиска лейблов</td></tr>                   <tr><td><strong>L</strong></td><td>Выход из аккаунта</td></tr>                 </tbody>               </table>             </div>           </section>         </main>
                {{ labels_payload|json_script:"investor-labels-data" }}         <script src="{% static 'investor/dashboard.js' %}"></script>         <script src="{% static 'common/theme_preferences.js' %}"></script>
       </body>       </html>       
       
       
       
       
       
       
       
       
       ```
       
       ---
       
       ## Файл: `tokens\templates\label\dashboard.html`
       
       ```html
       {% load static %}
       <!doctype html>
       <html lang="ru">
       <head>
         <meta charset="utf-8">
         <title>Панель лейбла · {{ label.name }}</title>
         <meta name="viewport" content="width=device-width,initial-scale=1">
         <meta name="csrf-token" content="{{ csrf_token }}">
         <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">
         <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.6/dist/chart.umd.min.js"></script>
         <style>
           :root {             --bg: #040615;             --panel: #0f1535;             --panel-soft: #181d45;             --text: #f6f6ff;             --muted: rgba(255,255,255,0.68);             --accent: #4ce0b3;             --accent-alt: #6c63ff;             --danger: #ff6584;             --line: rgba(255,255,255,0.14);             --main-shadow: 0 30px 40px rgba(4,6,21,0.6);           }           body[data-theme="light"] {             --bg: #eef2ff;             --panel: #ffffff;             --panel-soft: #f5f7ff;             --text: #0f172a;             --muted: rgba(15,23,42,0.64);             --accent: #0ea5e9;             --accent-alt: #2563eb;             --danger: #dc2626;             --line: rgba(15,23,42,0.16);             --main-shadow: 0 16px 34px rgba(15,23,42,0.18);           }           * { box-sizing: border-box; }
           body {
             margin: 0;
             font-family: 'Poppins', sans-serif;
             background: radial-gradient(circle at 15% 20%, rgba(76,224,179,.25), transparent 40%),
                         radial-gradient(circle at 85% 0, rgba(108,99,255,.25), transparent 45%),
                         var(--bg);
             color: var(--text);
             min-height: 100vh;
           }
           header {
             padding: 32px clamp(16px,5vw,72px) 0;
             display: flex;
             flex-wrap: wrap;
             align-items: center;
             justify-content: space-between;
             gap: 14px;
           }
           header h1 { margin: 0; font-size: clamp(28px,4vw,44px); }
           header .meta { color: var(--muted); }
           .stats-grid {
             margin: 24px clamp(16px,5vw,72px);
             display: grid;
             grid-template-columns: repeat(auto-fit,minmax(200px,1fr));
             gap: 16px;
           }
           .stat-card {             background: var(--panel);             border-radius: 24px;             padding: 20px;             border: 1px solid var(--line);           }           .stat-card h3 {
             margin: 0 0 6px;
             text-transform: uppercase;
             letter-spacing: 0.1em;
             color: var(--muted);
             font-size: 13px;
           }
           .stat-value { font-size: 30px; font-weight: 600; }
           .panel {             margin: 0 clamp(16px,5vw,72px) 60px;             background: var(--panel);             border-radius: 32px;             padding: 30px;             border: 1px solid var(--line);             box-shadow: var(--main-shadow);           }           .tab-buttons {
             display: flex;
             flex-wrap: wrap;
             gap: 12px;
             margin-bottom: 20px;
           }
           .tab-button {             padding: 10px 20px;             border-radius: 999px;             border: 1px solid var(--line);             background: rgba(127,127,127,0.12);             color: var(--muted);             font-weight: 600;             cursor: pointer;             transition: all .15s ease;           }
           .tab-button.active {
             background: linear-gradient(120deg, var(--accent), var(--accent-alt));
             color: #fff;
             border-color: transparent;
           }
           .tab-panel { display: none; }
           .tab-panel.active { display: block; }
           table {
             width: 100%;
             border-collapse: collapse;
             font-size: 14px;
           }
           thead th {
             text-transform: uppercase;
             letter-spacing: 0.08em;
             color: var(--muted);             font-size: 12px;             padding: 12px 8px;             border-bottom: 1px solid var(--line);           }           tbody td {             padding: 12px 8px;             border-bottom: 1px solid var(--line);           }           .primary-btn,
           .secondary-btn {
             border: none;
             border-radius: 16px;
             padding: 10px 18px;
             font-weight: 600;
             cursor: pointer;
             transition: transform .1s ease;
           }
           .primary-btn {
             background: linear-gradient(120deg, var(--accent), var(--accent-alt));
             color: #fff;
           }
           .secondary-btn {             background: rgba(127,127,127,0.16);             color: var(--text);           }           .contact-chip {             display: flex;             align-items: center;             gap: 6px;             padding: 8px 16px;             border-radius: 999px;             border: 1px solid var(--line);             background: rgba(127,127,127,0.10);             color: var(--muted);             font-size: 13px;           }           .contact-chip a {             color: var(--text);             font-weight: 600;             text-decoration: none;           }           .space-between {
             display: flex;
             align-items: center;
             justify-content: space-between;
             gap: 12px;
             flex-wrap: wrap;
           }
           .request-actions {
             display: flex;
             gap: 10px;
             flex-wrap: wrap;
           }
           .info-card {             margin: 10px 0 22px;             padding: 16px;             border-radius: 18px;             border: 1px solid var(--line);             background: var(--panel-soft);           }           .mini-table {
             width: 100%;
             border-collapse: collapse;
             font-size: 13px;
             margin-top: 10px;
           }
           .mini-table th,           .mini-table td {             padding: 6px;             border-bottom: 1px solid var(--line);           }           .section-title {
             display: flex;
             align-items: center;
             justify-content: space-between;
             gap: 12px;
             flex-wrap: wrap;
             margin: 18px 0 12px;
           }
           .message { min-height: 18px; font-size: 13px; margin-top: 6px; }
           .pill { padding: 4px 12px; border-radius: 999px; background: rgba(127,127,127,0.16); font-size: 12px; }           .modal {
             position: fixed;
             inset: 0;
             background: rgba(4,6,21,0.85);
             display: none;
             align-items: center;
             justify-content: center;
             z-index: 1000;
             padding: 40px 16px;
           }
           .modal-content {             background: var(--panel-soft);             border-radius: 28px;             padding: 28px;             width: min(560px, 92vw);             border: 1px solid var(--line);             position: relative;           }           .modal-close {
             position: absolute;
             right: 24px;
             top: 16px;
             font-size: 24px;
             background: none;
             border: none;
             color: var(--muted);
             cursor: pointer;
           }
           .form-grid {
             display: grid;
             grid-template-columns: repeat(auto-fit,minmax(220px,1fr));
             gap: 12px;
             margin-top: 16px;
           }
           .form-grid label {
             display: flex;
             flex-direction: column;
             gap: 4px;
             font-size: 13px;
             color: var(--muted);
           }
           .form-grid input,           .form-grid select,           .form-grid textarea {             border-radius: 14px;             border: 1px solid var(--line);             background: rgba(127,127,127,0.08);             color: var(--text);             padding: 10px;           }           .styled-select {             position: relative;           }           .styled-select select {             width: 100%;             appearance: none;             background: linear-gradient(120deg, rgba(108,99,255,.15), rgba(76,224,179,.15));             border: 1px solid var(--line);             padding-right: 36px;             color: var(--text);           }           body[data-theme="dark"] select option { background: #0f172a; color: #f8fafc; }           body[data-theme="light"] select option { background: #ffffff; color: #0f172a; }           .styled-select .select-arrow {             position: absolute;             top: 50%;             right: 12px;             width: 10px;             height: 10px;             border-right: 2px solid rgba(255,255,255,0.7);             border-bottom: 2px solid rgba(255,255,255,0.7);             transform: translateY(-50%) rotate(45deg);             pointer-events: none;           }           #labelIndexChart {             width: 100%;             min-height: 260px;           }           @media (max-width:1200px) {             .panel { margin: 0 clamp(16px,4vw,40px) 40px; padding: 24px; }           }           @media (max-width:900px) {             header { padding: 20px 16px 0; }             .stats-grid { margin: 16px; }             .tab-button { padding: 8px 14px; font-size: 13px; }             thead th, tbody td { padding: 8px 6px; font-size: 13px; }           }           @media (max-width:640px) {             .panel { margin: 0 10px 24px; padding: 14px; border-radius: 18px; }             .stats-grid { grid-template-columns: 1fr; }             .space-between, .request-actions { flex-direction: column; align-items: stretch; }             .primary-btn, .secondary-btn { width: 100%; }           }         </style>       </head>
       <body data-theme="dark">         <header>
           <div>
             <p class="meta">Панель лейбла</p>
             <h1>{{ label.name }}</h1>
           </div>
           <div class="meta">Последнее обновление:
             <span
               data-datetime-iso="{{ last_update|date:'c' }}"               data-date-only="0"             >{{ last_update|date:"d.m.Y H:i" }}</span>           </div>           <div class="contact-chip">             <span>Почта эмитента:</span>             <a href="mailto:{{ contact_email }}">{{ contact_email }}</a>           </div>           <button class="secondary-btn" id="label-logout">Выйти</button>         </header>       
         <section class="stats-grid">
           <article class="stat-card"><h3>Куплено всего</h3><p class="stat-value" id="stat-total-tokens">{{ stats.total_tokens|default:"0" }}</p></article>
           <article class="stat-card"><h3>Средняя цена</h3><p class="stat-value" id="stat-avg-price">{{ stats.avg_price|default:"0"|floatformat:2 }} ₽</p></article>
           <article class="stat-card"><h3>Доступно для продажи</h3><p class="stat-value" id="stat-available">{{ stats.available|default:"0" }}</p></article>
           <article class="stat-card"><h3>Активные сделки</h3><p class="stat-value" id="stat-active-deals">{{ stats.active_deals|default:"0" }}</p></article>
           <article class="stat-card"><h3>Инвестиции</h3><p class="stat-value" id="stat-total-spent">{{ stats.total_spent|default:"0"|floatformat:2 }} ₽</p></article>
           <article class="stat-card"><h3>Прибыль</h3><p class="stat-value" id="stat-pnl">{{ stats.pnl|default:"0"|floatformat:2 }} ₽</p></article>
           <article class="stat-card"><h3>Индекс лейбла</h3><p class="stat-value" id="stat-label-index">{{ stats.label_index|default:"0"|floatformat:2 }} ₽</p></article>
         </section>
       
         <main class="panel">
           <div class="tab-buttons">
             <button class="tab-button active" data-tab="tokens">Мой токен</button>             <button class="tab-button" data-tab="balances">Баланс</button>
             <button class="tab-button" data-tab="requests">Запросы</button>
             <button class="tab-button" data-tab="deals">Сделки</button>
             <button class="tab-button" data-tab="index">Индекс</button>
             <button class="tab-button" data-tab="profit">Прибыль</button>
             <button class="tab-button" data-tab="history">История</button>
             <button class="tab-button" data-tab="news">Новости</button>
             <button class="tab-button" data-tab="settings">Настройки</button>
           </div>
       
           <section class="tab-panel active" data-tab-panel="tokens">
             <div class="section-title">
               <h3>Мой токен</h3>               <div class="pill" id="tokens-count">Не назначен</div>             </div>             <div class="table-card">               <table>                 <thead>                   <tr><th>Базовый токен</th><th>Название для инвестора</th><th>Куплено у эмитента</th><th>Цена</th><th>Доступно</th><th></th></tr>                 </thead>                 <tbody id="issuer-tokens-body">                   <tr><td colspan="6">Данные загружаются...</td></tr>
                 </tbody>
               </table>             </div>             <div class="message" id="tokens-message"></div>
           </section>
       
           <section class="tab-panel" data-tab-panel="balances">
             <div class="section-title">
               <h3>Баланс токенов</h3>
               <div class="pill" id="balances-status">Обновление...</div>
             </div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Токен</th><th>Количество</th><th>Последнее обновление</th><th></th></tr>
                 </thead>
                 <tbody id="label-balances-body">
                   <tr><td colspan="4">Баланс загружается...</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="balances-message"></div>
           </section>
       
       
           <section class="tab-panel" data-tab-panel="requests">
             <div class="section-title space-between">
               <div>
                 <h3>Заявки на покупку у эмитента</h3>
                 <p class="meta">Новых: <span class="pill" id="requests-status">{{ pending_label_requests }}</span></p>
               </div>
               <div class="request-actions">
                 <button class="secondary-btn" id="refresh-demand">Обновить рекомендации</button>
                 <button class="primary-btn" id="open-topup-modal">Пополнить кошелёк</button>
               </div>
             </div>
             <div class="info-card" id="demand-recommendation">
               <p>Подгрузите рекомендации, чтобы увидеть сколько токенов заказать у эмитента.</p>
             </div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Токен</th><th>Цена</th><th>Количество</th><th>Статус</th><th>Действия</th></tr>
                 </thead>
                 <tbody id="requests-body">
                   <tr><td colspan="5">Заявки не найдены.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="requests-table-message"></div>
       
             <div class="section-title">
               <div>
                 <h3>Заявки от инвесторов</h3>
                 <p class="meta">Новых: <span class="pill" id="investor-requests-status">{{ pending_investor_requests }}</span></p>
               </div>
             </div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Инвестор</th><th>Токен</th><th>Цена</th><th>Количество</th><th>Статус</th><th>Действия</th></tr>
                 </thead>
                 <tbody id="investor-requests-body">
                   <tr><td colspan="6">Активных заявок от инвесторов нет.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="investor-requests-message"></div>
           </section>
           <section class="tab-panel" data-tab-panel="deals">
             <div class="section-title">
               <h3>Сделки и транзакции</h3>
               <div>
                 <button class="secondary-btn" id="export-deals">Экспорт CSV</button>
               </div>
             </div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Дата</th><th>Токен</th><th>Цена</th><th>Количество</th><th>Сумма</th><th>Инвестор</th><th></th></tr>
                 </thead>
                 <tbody id="deals-body">
                   <tr><td colspan="7">История сделок появится здесь.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="deals-message"></div>
           </section>
       
           <section class="tab-panel" data-tab-panel="index">             <div class="section-title">               <h3>Индекс лейбла</h3>               <div class="pill" id="label-index-status">График обновляется...</div>             </div>             <div class="filters" style="margin-bottom:10px">               <input type="date" id="label-index-date-from">               <input type="date" id="label-index-date-to">               <button type="button" class="secondary-btn" id="label-index-apply">Применить период</button>               <button type="button" class="secondary-btn" id="label-index-export">Экспорт CSV</button>             </div>             <canvas id="labelIndexChart" height="240"></canvas>           </section>       
           <section class="tab-panel" data-tab-panel="profit">
             <div class="section-title">
               <h3>Прибыль по токенам</h3>
               <div class="pill" id="profit-status">Ожидание...</div>
             </div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Токен</th><th>Затраты</th><th>Выручка</th><th>Прибыль</th></tr>
                 </thead>
                 <tbody id="profit-body">
                   <tr><td colspan="4">Нет данных.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="profit-message"></div>
           </section>
       
           <section class="tab-panel" data-tab-panel="history">
             <div class="section-title"><h3>История операций</h3></div>
             <div class="table-card">
               <table>
                 <thead>
                   <tr><th>Дата</th><th>Тип</th><th>Описание</th><th>Сумма</th></tr>
                 </thead>
                 <tbody id="history-body">
                   <tr><td colspan="4">История пуста.</td></tr>
                 </tbody>
               </table>
             </div>
             <div class="message" id="history-message"></div>
           </section>
       
           <section class="tab-panel" data-tab-panel="news">
             <div class="section-title">
               <h3>Новости и уведомления</h3>
               <button class="secondary-btn" id="refresh-news">Обновить</button>
             </div>
             <div id="news-list">
               <p>Новости появятся здесь.</p>
             </div>
             <div class="message" id="news-message"></div>
           </section>
       
           <section class="tab-panel" data-tab-panel="settings">
             <div class="section-title"><h3>Профиль лейбла</h3></div>
             <form id="label-settings-form" class="form-grid">               <label>Название<input name="name" value="{{ label.name }}"></label>
               <label>Баланс<input name="cash_balance" value="{{ label.cash_balance }}"></label>
               <label>Лимит продаж<input name="sales_limit" value="{{ label.sales_limit }}"></label>
               <label>URL аватара<input name="avatar_url" value="{{ label.avatar_url|default:'' }}"></label>
               <label>Популярность<input name="popularity_score" value="{{ label.popularity_score|default:'0' }}"></label>
               <label>Прибыльность<input name="profitability_score" value="{{ label.profitability_score|default:'0' }}"></label>
               <button class="primary-btn" type="submit">Обновить профиль</button>             </form>             <div class="section-title" style="margin-top:20px"><h3>Тема интерфейса</h3></div>             <div class="form-grid">               <label>Тема                 <select id="theme-select">                   <option value="light">Светлая</option>                   <option value="dark">Тёмная</option>                 </select>               </label>               <label>Формат даты                 <select id="date-format-select">                   <option value="DD.MM.YYYY">DD.MM.YYYY</option>                   <option value="YYYY-MM-DD">YYYY-MM-DD</option>                 </select>               </label>               <label>Формат времени                 <select id="time-format-select">                   <option value="24h">24-hour (23:59)</option>                   <option value="12h">12-hour (11:59 PM)</option>                 </select>               </label>               <label>Telegram chat ID                 <input id="telegram-chat-id" type="text" placeholder="Например: 123456789">               </label>               <div class="meta">                 Восстановление пароля только через Telegram-бота @GraphBotGleb_bot: POST /api/auth/reset_password/ с telegram_chat_id.               </div>               <div style="display:flex;align-items:end;gap:8px">                 <button class="secondary-btn" type="button" id="theme-save-btn">Сохранить настройки</button>               </div>             </div>             <div class="message" id="theme-message"></div>             <div class="info-card" style="margin-top:10px">               <h4 style="margin:0 0 8px">Горячие клавиши</h4>               <p class="meta">Используйте с зажатым <strong>Alt + Shift</strong>:</p>               <table class="mini-table">                 <tbody>                   <tr><td><strong>1..9</strong></td><td>Переход по вкладкам</td></tr>                   <tr><td><strong>R</strong></td><td>Обновить дашборд (статистика, токены, заявки, баланс, прибыль)</td></tr>                   <tr><td><strong>L</strong></td><td>Выход из аккаунта</td></tr>                 </tbody>               </table>             </div>             <div class="message" id="settings-message"></div>           </section>         </main>
       
         {% include 'label/modals/buy.html' %}
         <div class="modal" id="label-sell-modal">
           <div class="modal-content">
             <button class="modal-close" data-close-modal>&times;</button>
             <h3>Продать инвестору</h3>
             <form id="label-sell-form" class="form-grid">               <label>Токен<input name="token_name" readonly></label>               <label>Инвестор
                 <select name="investor_id" required>
                   {% for investor in investors %}
                     <option value="{{ investor.id }}">{{ investor.name }}</option>
                   {% endfor %}
                 </select>
               </label>
               <label>Количество<input type="number" name="amount" min="0" step="0.0001" required></label>
               <label>Цена, ₽<input type="number" name="price_per_token" min="0" step="0.0001" required></label>
               <label class="wide">Комментарий<textarea name="comment" rows="2"></textarea></label>
               <button class="primary-btn" type="submit">Продать</button>
             </form>
             <div class="message" id="label-sell-message"></div>
           </div>
         </div>
       
         <div class="modal" id="label-topup-modal">
           <div class="modal-content">
             <button class="modal-close" data-close-modal>&times;</button>
             <h3>Пополнить кошелёк</h3>
             <form id="label-topup-form" class="form-grid">               <label>Токен                 <input type="text" id="topup-token-name" readonly>               </label>
               <label>Рекомендовано к заказу
                 <input type="text" id="topup-recommended" readonly>
               </label>
               <label>Цена, ₽
                 <input type="number" name="price" min="0" step="0.0001" required>
               </label>
               <label>Количество
                 <input type="number" name="quantity" min="0" step="0.0001" required>
               </label>
               <label class="wide">Комментарий
                 <textarea name="comment" rows="2"></textarea>
               </label>
               <button class="primary-btn" type="submit">Отправить заявку</button>
             </form>
             <div class="message" id="topup-message"></div>
           </div>
         </div>
       
         {% include 'label/modals/request_accept.html' %}
         {% include 'label/modals/details.html' %}
       
         <script src="{% static 'label/dashboard.js' %}"></script>
         <script src="{% static 'label/charts.js' %}"></script>
         {{ initial_label_requests|json_script:"label-initial-issuer-requests" }}
         {{ initial_investor_requests|json_script:"label-initial-investor-requests" }}
         {{ initial_demand|json_script:"label-initial-demand" }}
         <script src="{% static 'label/requests.js' %}"></script>
         <script src="{% static 'label/deals.js' %}"></script>
         <script src="{% static 'label/history.js' %}"></script>         <script src="{% static 'label/news.js' %}"></script>         <script src="{% static 'label/settings.js' %}"></script>         <script src="{% static 'common/theme_preferences.js' %}"></script>       </body>       </html>       
       
       
       
       ```
       
       ---
       
       ## Файл: `tokens\templates\label\modals\buy.html`
       
       ```html
       <div class="modal" id="buy-modal">         <div class="modal-content">           <button class="modal-close" data-close-modal>&times;</button>           <h3 id="buy-modal-title">Покупка токенов</h3>           <form id="buy-form" class="form-grid">             <label>               Токен               <input name="token_name" readonly>             </label>             <label>               Цена, ₽               <input type="number" name="price" min="0" step="0.0001" required>             </label>             <label>               Количество               <input type="number" name="quantity" min="0" step="0.0001" required>             </label>             <label class="wide">               Комментарий               <textarea name="comment" rows="3"></textarea>             </label>             <button class="primary-btn" type="submit">Купить</button>           </form>           <div class="message" id="buy-message"></div>         </div>       </div>       
       ```
       
       ---
       
       ## Файл: `tokens\templates\label\modals\details.html`
       
       ```html
       <div class="modal" id="deal-details-modal">         <div class="modal-content">           <button class="modal-close" data-close-modal>&times;</button>           <h3>Детали сделки</h3>           <div id="deal-details-body">             <p>Здесь появится информация о сделке.</p>
           </div>
         </div>       </div>       
       ```
       
       ---
       
       ## Файл: `tokens\templates\label\modals\request_accept.html`
       
       ```html
       <div class="modal" id="request-modal">         <div class="modal-content">           <button class="modal-close" data-close-modal>&times;</button>           <h3>Запрос на покупку токенов</h3>
           <div class="request-details">
             <p>Токен: <strong id="request-token-name"></strong></p>             <p>Цена: <strong id="request-price"></strong></p>             <p>Количество: <strong id="request-qty"></strong></p>             <p>Статус: <strong id="request-status"></strong></p>           </div>           <div class="form-grid" id="request-payment-fields">             <label>Способ оплаты               <div class="styled-select">                 <select id="request-method">                   <option value="">Выберите способ оплаты</option>                   <option value="sbp">СБП</option>                   <option value="card">Карта</option>                   <option value="other">Другое</option>                 </select>                 <span class="select-arrow"></span>               </div>             </label>             <label>Комментарий               <input id="request-reference" type="text" placeholder="Комментарий или ссылка на оплату">             </label>           </div>           <div class="form-grid">             <button class="primary-btn" id="request-pay">Оплатить</button>             <button class="secondary-btn" id="request-cancel">Отменить</button>           </div>           <div class="message" id="request-message"></div>         </div>       </div>       
       ```
       
       ---
       
       ## Файл: `tokens\templates\tokens\issuer_dashboard.html`
       
       ```html
       {% load static %}       <!doctype html>       <html lang="ru">       <head>         <meta charset="utf-8">         <title>Панель эмитента {{ issuer.name }}</title>         <meta name="viewport" content="width=device-width,initial-scale=1">         <meta name="csrf-token" content="{{ csrf_token }}">         <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap" rel="stylesheet">         <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.6/dist/chart.umd.min.js" defer></script>         <style>           :root{--bg:#030712;--panel:#0f172a;--soft:#142041;--txt:#f8fafc;--muted:rgba(248,250,252,.65);--accent:#60a5fa;--accent2:#c084fc;--danger:#f87171;--success:#34d399}           *{box-sizing:border-box}           body{margin:0;font-family:"Inter",sans-serif;background:linear-gradient(135deg,rgba(96,165,250,.2),transparent),var(--bg);color:var(--txt);min-height:100vh;padding-bottom:64px}           header{padding:28px clamp(16px,6vw,90px) 12px;display:flex;flex-wrap:wrap;align-items:flex-start;gap:16px;justify-content:space-between}           h1{margin:0;font-size:clamp(26px,4vw,42px)}           .muted{color:var(--muted);font-size:14px}           .controls{display:flex;flex-wrap:wrap;gap:10px}           button{border:none;border-radius:999px;padding:10px 18px;font-weight:600;cursor:pointer;background:#e2e8f0;color:#0f172a}           button.primary{background:linear-gradient(120deg,var(--accent),var(--accent2));color:#fff}           button.ghost{background:transparent;border:1px solid rgba(255,255,255,.2);color:var(--txt)}           button.danger{background:var(--danger);color:#fff}           .grid{padding:0 clamp(16px,6vw,90px);display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:16px}           .metric{background:var(--panel);border-radius:22px;padding:18px;border:1px solid rgba(255,255,255,.04)}           .metric h4{margin:0;font-size:12px;letter-spacing:.08em;color:var(--muted)}           .metric p{margin:10px 0 0;font-size:28px;font-weight:600}           main{margin:30px clamp(16px,6vw,90px);background:rgba(15,23,42,.95);border-radius:32px;padding:26px;border:1px solid rgba(255,255,255,.04);box-shadow:0 24px 48px rgba(0,0,0,.45)}           .tabs{display:flex;flex-wrap:wrap;gap:10px;margin-bottom:20px}           .tabs button{background:rgba(255,255,255,.06);border:none;color:var(--muted)}           .tabs button.active{background:linear-gradient(120deg,var(--accent),var(--accent2));color:#fff}           .panel{display:none}           .panel.active{display:block}           table{width:100%;border-collapse:collapse;font-size:14px}           th,td{padding:10px;border-bottom:1px solid rgba(255,255,255,.06);text-align:left}           th{text-transform:uppercase;font-size:11px;letter-spacing:.08em;color:var(--muted)}           .status{border-radius:999px;padding:4px 10px;font-size:12px;text-transform:uppercase}           .status.active{background:rgba(52,211,153,.18);color:var(--success)}           .status.paused{background:rgba(248,113,113,.18);color:var(--danger)}           .cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:14px}           .card{background:var(--soft);padding:18px;border-radius:18px;border:1px solid rgba(255,255,255,.05)}           .timeline{display:flex;flex-direction:column;gap:12px}           .timeline article{border-bottom:1px solid rgba(255,255,255,.04);padding-bottom:10px}           .modal{position:fixed;inset:0;background:rgba(0,0,0,.6);display:none;align-items:center;justify-content:center;z-index:30;padding:16px}           .modal.active{display:flex}           .modal-box{background:var(--panel);border-radius:24px;padding:20px;width:min(520px,92vw);border:1px solid rgba(255,255,255,.08)}           form{display:flex;flex-direction:column;gap:12px}           label{font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);display:flex;flex-direction:column;gap:6px}           input,select,textarea{border-radius:14px;border:1px solid rgba(255,255,255,.15);background:rgba(255,255,255,.04);color:var(--txt);padding:9px 10px;font-family:inherit}           textarea{min-height:90px}           .toast-box{position:fixed;top:20px;right:20px;display:flex;flex-direction:column;gap:10px;z-index:60}           .toast{min-width:220px;background:var(--panel);border-left:4px solid var(--accent);padding:10px 14px;border-radius:14px;box-shadow:0 18px 28px rgba(0,0,0,.45)}           .toast.error{border-color:var(--danger)}         </style>       </head>       <body>         <header>           <div>             <h1>Панель эмитента — {{ issuer.name }}</h1>             <p class="muted">Обновлено {{ summary.last_update|date:"d.m.Y H:i" }}</p>           </div>           <div class="controls">             <button class="ghost" data-modal-open="modal-emission">Эмиссия</button>             <button class="primary" data-modal-open="modal-create-token">Создать токен</button>             <button class="danger" id="btn-logout">Выйти</button>           </div>         </header>                <section class="grid">           <article class="metric"><h4>Выпущено</h4><p>{{ summary.total_minted|default:0 }}</p><span class="muted">Доступно: {{ summary.available_supply|default:"-" }}</span></article>           <article class="metric"><h4>Средняя цена</h4><p>${{ summary.price|default:0 }}</p><span class="muted">Лейблов: {{ summary.active_labels|default:0 }}</span></article>           <article class="metric"><h4>Доход эмитента</h4><p>${{ summary.revenue|default:0 }}</p><span class="muted">ID: {{ issuer.id }}</span></article>           <article class="metric"><h4>Последняя эмиссия</h4><p>{{ summary.last_issue|date:"d.m.Y" }}</p><span class="muted">UTC</span></article>         </section>                <main>           <div class="tabs">             <button class="active" data-tab="tokens">Токены</button>             <button data-tab="requests">Запросы лейблов</button>             <button data-tab="deals">Сделки</button>             <button data-tab="limits">Лейблы и лимиты</button>             <button data-tab="emissions">История эмиссий</button>             <button data-tab="monitoring">Мониторинг</button>             <button data-tab="news">Новости</button>             <button data-tab="settings">Настройки</button>           </div>                  <section class="panel active" data-panel="tokens">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Все токены</h2>               <button class="ghost" data-modal-open="modal-create-token">Новый токен</button>             </div>             <table>               <thead><tr><th>Название</th><th>Символ</th><th>Цена</th><th>Выпущено</th><th>Макс</th><th>Статус</th><th></th></tr></thead>               <tbody>                 {% for token in tokens %}                 <tr>                   <td><strong>{{ token.name }}</strong><br><span class="muted">{{ token.description|default:"-" }}</span></td>                   <td>{{ token.symbol }}</td><td>${{ token.price|default:0 }}</td>                   <td>{{ token.supply|default:0 }}</td><td>{{ token.max_supply|default:"∞" }}</td>                   <td><span class="status {% if token.is_active %}active{% else %}paused{% endif %}">{% if token.is_active %}Активен{% else %}Пауза{% endif %}</span></td>                   <td><button class="ghost js-edit-token"                               data-id="{{ token.id }}"                               data-name="{{ token.name|escapejs }}"                               data-price="{{ token.price }}"                               data-max="{{ token.max_supply }}"                               data-description="{{ token.description|default_if_none:''|escapejs }}"                               data-active="{{ token.is_active|yesno:'1,0' }}">Редактировать</button></td>                 </tr>                 {% empty %}<tr><td colspan="7">Нет токенов</td></tr>{% endfor %}               </tbody>             </table>           </section>                  <section class="panel" data-panel="requests">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Запросы лейблов</h2>               <button class="ghost" data-modal-open="modal-request">Создать запрос</button>             </div>
             <h3>На выпуск токенов</h3>
             <table>
               <thead><tr><th>Лейбл</th><th>Токен</th><th>Кол-во</th><th>Цена</th><th>Статус</th><th></th></tr></thead>               <tbody>                 {% for req in token_requests %}                 <tr>                   <td>{{ req.label.name|default:"-" }}</td>                   <td>{{ req.token_name }} ({{ req.symbol }})</td>                   <td>{{ req.quantity }}</td>                   <td>${{ req.price }}</td>                   <td>{{ req.get_status_display }}</td>                   <td class="controls">                     <button class="ghost js-token-request" data-action="approve" data-id="{{ req.id }}">Одобрить</button>                     <button class="ghost js-token-request" data-action="reject" data-id="{{ req.id }}">Отклонить</button>                     <button class="ghost js-token-request" data-action="fulfill" data-id="{{ req.id }}">Завершить</button>                   </td>                 </tr>                 {% empty %}<tr><td colspan="6">Заявок нет</td></tr>{% endfor %}               </tbody>             </table>                    <h3 style="margin-top:26px">На покупку токенов</h3>             <table>               <thead><tr><th>Лейбл</th><th>Токен</th><th>Количество</th><th>Цена</th><th>Статус</th><th></th></tr></thead>               <tbody>                 {% for order in orders %}                 <tr>                   <td>{{ order.label }}</td><td>{{ order.token }}</td><td>{{ order.quantity }}</td><td>${{ order.price }}</td><td>{{ order.status }}</td>                   <td class="controls">                     <button class="ghost js-label-request" data-action="approve" data-id="{{ order.id }}">Одобрить</button>                     <button class="ghost js-label-request" data-action="reject" data-id="{{ order.id }}">Отклонить</button>                     <button class="ghost js-partial" data-id="{{ order.id }}" data-quantity="{{ order.quantity }}" data-price="{{ order.price }}">Частично</button>                   </td>                 </tr>                 {% empty %}<tr><td colspan="6">Нет данных</td></tr>{% endfor %}               </tbody>             </table>           </section>                  <section class="panel" data-panel="deals">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Сделки</h2>               <button class="primary" data-modal-open="modal-deal">Новая сделка</button>             </div>             <div class="cards">               <article class="card">                 <h3>Активность лейблов</h3>                 <div class="timeline">                   {% for order in orders %}                   <article><strong>{{ order.label }}</strong><span class="muted">{{ order.quantity }} × ${{ order.price }} — {{ order.status }}</span></article>                   {% empty %}<p class="muted">Здесь появятся последние заявки.</p>{% endfor %}                 </div>               </article>               <article class="card">                 <h3>Статистика</h3>                 <p>Активных лейблов: {{ summary.active_labels|default:0 }}</p>                 <p>Доступно токенов: {{ summary.available_supply|default:"-" }}</p>                 <p>Средний чек: {% if orders %}${{ orders.0.price }}{% else %}—{% endif %}</p>               </article>             </div>           </section>                  <section class="panel" data-panel="limits">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Лейблы и лимиты</h2>
               <button class="ghost" data-modal-open="modal-limit">Настроить лимит</button>
             </div>             <div class="cards">               {% for label in labels_summary %}               <article class="card">                 <h3>{{ label.name }}</h3>                 <p class="muted">Контакт {{ label.contact }}</p>                 <p>Куплено: {{ label.quantity }}</p>                 <p>Лимит: {{ label.limit|default:"—" }}</p>                 <p>Рейтинг: {{ label.rating|default:"-" }}</p>                 <button class="ghost" data-modal-open="modal-limit" data-label-id="{{ label.id }}" data-label-limit="{{ label.limit|default_if_none:'' }}">Изменить</button>               </article>               {% empty %}<p class="muted">Лейблов нет</p>{% endfor %}             </div>           </section>                  <section class="panel" data-panel="emissions">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>История эмиссий</h2>               <button class="ghost" id="btn-export">Экспорт CSV</button>             </div>             <table id="emissions-table">               <thead><tr><th>Дата</th><th>Токен</th><th>Объем</th><th>Комментарий</th></tr></thead>               <tbody>                 {% for emission in emissions %}                 <tr><td>{{ emission.date|date:"d.m.Y H:i" }}</td><td>{{ emission.token }}</td><td>{{ emission.quantity }}</td><td>{{ emission.comment }}</td></tr>                 {% empty %}<tr><td colspan="4">Нет эмиссий</td></tr>{% endfor %}               </tbody>             </table>           </section>                  <section class="panel" data-panel="monitoring">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Мониторинг</h2>               <button class="ghost" data-modal-open="modal-emission">Настроить правила</button>             </div>             <div class="cards">               <article class="card" style="grid-column:span 2"><canvas id="chart-demand" height="160"></canvas></article>               <article class="card">                 <h3>Аналитика</h3>                 <p>График показывает динамику спроса со стороны лейблов. Используйте его для прогнозирования новых выпусков и лимитов.</p>
                 <p>Отчеты по лейблам формируются автоматически на стороне API.</p>
               </article>
             </div>           </section>                  <section class="panel" data-panel="news">             <div class="controls" style="justify-content:space-between;margin-bottom:14px">               <h2>Новости</h2>               <button class="primary" data-modal-open="modal-announcement">Новое объявление</button>             </div>             <div class="timeline">               {% for entry in news_feed %}               <article><strong>{{ entry.title }}</strong><p>{{ entry.text }}</p><span class="muted">{{ entry.timestamp|date:"d.m.Y H:i" }}</span></article>               {% empty %}<p class="muted">Новостей пока нет</p>{% endfor %}             </div>           </section>                  <section class="panel" data-panel="settings">             <h2>Настройки</h2>
             <p class="muted">Вы можете завершить сессию и очистить токены. Все кнопки панели выполняют запросы к DRF.</p>
             <button class="danger" id="btn-logout-secondary">Выйти</button>
           </section>
         </main>                {% comment %} Модальные окна {% endcomment %}         <div class="modal" id="modal-create-token">           <div class="modal-box">             <h3>Создать токен</h3>             <form id="form-create-token">               <label>Название<input name="name" required></label>               <label>Символ<input name="symbol" maxlength="20" required></label>               <label>Макс. объем<input type="number" step="0.00000001" name="max_supply"></label>               <label>Начальная цена<input type="number" step="0.00000001" name="base_price" required></label>               <label>Начальная эмиссия<input type="number" step="0.00000001" name="initial_amount"></label>               <label>Описание<textarea name="description"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Создать</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-edit-token">           <div class="modal-box">
             <h3>Редактирование токена</h3>
             <form id="form-edit-token">
               <input type="hidden" name="token_id">               <label>Название<input name="name" required></label>               <label>Цена<input type="number" step="0.00000001" name="price" required></label>               <label>Макс. объем<input type="number" step="0.00000001" name="max_supply"></label>               <label>Статус<select name="is_active"><option value="true">Активен</option><option value="false">Пауза</option></select></label>               <label>Описание<textarea name="description"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Сохранить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-request">           <div class="modal-box">
             <h3>Создать запрос лейблу</h3>
             <form id="form-request">
               <label>Токен<select name="token_id" required><option value="">Выберите</option>{% for token in tokens %}<option value="{{ token.id }}">{{ token.name }} ({{ token.symbol }})</option>{% endfor %}</select></label>               <label>Лейбл<select name="label_id" required><option value="">Выберите</option>{% for label in labels %}<option value="{{ label.id }}">{{ label.name }}</option>{% endfor %}</select></label>               <label>Количество<input type="number" step="0.00000001" name="amount" required></label>               <label>Цена<input type="number" step="0.00000001" name="price_per_token" required></label>               <label>Комментарий<textarea name="comment"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Отправить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-deal">           <div class="modal-box">             <h3>Новая сделка</h3>             <form id="form-deal">               <label>Токен<select name="token_id" required><option value="">Выберите</option>{% for token in tokens %}<option value="{{ token.id }}">{{ token.name }} ({{ token.symbol }})</option>{% endfor %}</select></label>               <label>Лейбл<select name="label_id" required><option value="">Выберите</option>{% for label in labels %}<option value="{{ label.id }}">{{ label.name }}</option>{% endfor %}</select></label>               <label>Количество<input type="number" name="amount" step="0.00000001" required></label>               <label>Цена<input type="number" name="price_per_token" step="0.00000001" required></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Провести</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-limit">           <div class="modal-box">             <h3>Лимит лейбла</h3>             <form id="form-limit">               <label>Лейбл<select name="label_id" required><option value="">Выберите</option>{% for label in labels %}<option value="{{ label.id }}">{{ label.name }}</option>{% endfor %}</select></label>               <label>Лимит<input type="number" step="0.00000001" name="sales_limit" required></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Сохранить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-announcement">           <div class="modal-box">
             <h3>Новое объявление</h3>
             <form id="form-announcement">
               <label>Заголовок<input name="title" required></label>               <label>Текст<textarea name="message" required></textarea></label>               <label>Аудитория<select name="audience"><option value="all">Все</option><option value="labels">Лейблы</option><option value="investors">Инвесторы</option></select></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Опубликовать</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-emission">           <div class="modal-box">             <h3>Правила эмиссии</h3>             <form id="form-emission">               <label>Токен<select name="token_id" required><option value="">Выберите</option>{% for token in tokens %}<option value="{{ token.id }}">{{ token.name }} ({{ token.symbol }})</option>{% endfor %}</select></label>               <label>Макс. объем<input type="number" step="0.00000001" name="max_supply"></label>               <label>Ежедневный лимит<input type="number" step="0.00000001" name="daily_limit"></label>               <label>Базовая цена<input type="number" step="0.00000001" name="base_price"></label>               <label>Мин. цена<input type="number" step="0.00000001" name="min_price"></label>               <label>Комментарий<textarea name="comment"></textarea></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Закрыть</button><button class="primary">Сохранить</button></div>             </form>           </div>         </div>                <div class="modal" id="modal-partial">           <div class="modal-box">
             <h3>Частичное одобрение</h3>
             <form id="form-partial">
               <input type="hidden" name="order_id">               <label>Количество<input type="number" step="0.00000001" name="quantity" required></label>               <label>Цена<input type="number" step="0.00000001" name="price" required></label>               <div class="controls"><button type="button" class="ghost" data-modal-close>Отмена</button><button class="primary">Применить</button></div>             </form>           </div>         </div>                <div class="toast-box" id="toasts"></div>                <script>           document.addEventListener('DOMContentLoaded', () => {             const csrf = document.querySelector('meta[name="csrf-token"]').content;             const tabs = document.querySelectorAll('.tabs button');             const panels = document.querySelectorAll('.panel');             tabs.forEach(btn => btn.addEventListener('click', () => {               tabs.forEach(b => b.classList.toggle('active', b === btn));               panels.forEach(p => p.classList.toggle('active', p.dataset.panel === btn.dataset.tab));             }));                    const openModal = id => document.getElementById(id)?.classList.add('active');             const closeModal = modal => modal.classList.remove('active');             document.querySelectorAll('[data-modal-open]').forEach(btn => btn.addEventListener('click', () => {               if (btn.dataset.labelId) {                 const limitForm = document.getElementById('form-limit');                 limitForm.label_id.value = btn.dataset.labelId;                 limitForm.sales_limit.value = btn.dataset.labelLimit || '';               }               openModal(btn.dataset.modalOpen);             }));             document.querySelectorAll('[data-modal-close]').forEach(btn => btn.addEventListener('click', () => closeModal(btn.closest('.modal'))));             document.querySelectorAll('.modal').forEach(modal => modal.addEventListener('click', e => {               if (e.target === modal) closeModal(modal);             }));                    const toastBox = document.getElementById('toasts');             const notify = (msg, type='success') => {               const el = document.createElement('div');               el.className = `toast ${type}`;               el.textContent = msg;               toastBox.appendChild(el);               setTimeout(() => el.remove(), 4000);             };             const api = async (url, method='GET', body) => {               const res = await fetch(url, {                 method,                 headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },                 body: body ? JSON.stringify(body) : undefined,               });               const data = await res.json().catch(() => ({}));               if (!res.ok) throw new Error(data.detail || 'Ошибка запроса');               return data;             };                    document.getElementById('form-create-token').addEventListener('submit', async e => {               e.preventDefault();               const payload = Object.fromEntries(new FormData(e.target));               try {                 await api('/api/emitter/tokens/create/', 'POST', payload);                 notify('Токен создан');                 location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.querySelectorAll('.js-edit-token').forEach(btn => btn.addEventListener('click', () => {               const form = document.getElementById('form-edit-token');               form.token_id.value = btn.dataset.id;               form.name.value = btn.dataset.name;               form.price.value = btn.dataset.price || '';               form.max_supply.value = btn.dataset.max || '';               form.description.value = btn.dataset.description || '';               form.is_active.value = btn.dataset.active === '1' ? 'true' : 'false';               openModal('modal-edit-token');             }));             document.getElementById('form-edit-token').addEventListener('submit', async e => {               e.preventDefault();               const form = e.target;               const payload = {                 name: form.name.value,                 price: form.price.value,                 max_supply: form.max_supply.value || null,                 description: form.description.value,                 is_active: form.is_active.value === 'true',               };               try {                 await api(`/api/tokens/${form.token_id.value}/`, 'PATCH', payload);                 notify('Токен обновлен');                 location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-request').addEventListener('submit', async e => {               e.preventDefault();               try {                 await api('/api/emitter/deals/create/', 'POST', Object.fromEntries(new FormData(e.target)));                 notify('Запрос создан');               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-deal').addEventListener('submit', async e => {               e.preventDefault();               try {                 await api('/api/emitter/deals/', 'POST', Object.fromEntries(new FormData(e.target)));                 notify('Сделка проведена');                 location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-limit').addEventListener('submit', async e => {               e.preventDefault();               const payload = Object.fromEntries(new FormData(e.target));               try {                 await api(`/api/labels/${payload.label_id}/`, 'PATCH', { sales_limit: payload.sales_limit });                 notify('Лимит сохранен');                 location.reload();               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-announcement').addEventListener('submit', async e => {               e.preventDefault();               try {                 await api('/api/announcements/', 'POST', Object.fromEntries(new FormData(e.target)));                 notify('Объявление опубликовано');
                 location.reload();
               } catch (err) { notify(err.message, 'error'); }
             });                    document.getElementById('form-emission').addEventListener('submit', async e => {               e.preventDefault();               const payload = Object.fromEntries(new FormData(e.target));               const { token_id, ...rest } = payload;               try {                 await api(`/api/tokens/${token_id}/`, 'PATCH', rest);                 notify('Настройки сохранены');               } catch (err) { notify(err.message, 'error'); }             });                    document.getElementById('form-partial').addEventListener('submit', async e => {               e.preventDefault();               const payload = Object.fromEntries(new FormData(e.target));               try {                 await api(`/api/orders/${payload.order_id}/`, 'PATCH', {                   quantity: payload.quantity,                   price_per_unit: payload.price,                 });                 await api(`/api/emitter/label_requests/${payload.order_id}/approve/`, 'POST');                 notify('Частичное одобрение выполнено');
                 location.reload();
               } catch (err) { notify(err.message, 'error'); }
             });             document.querySelectorAll('.js-partial').forEach(btn => btn.addEventListener('click', () => {               const form = document.getElementById('form-partial');               form.order_id.value = btn.dataset.id;               form.quantity.value = btn.dataset.quantity;               form.price.value = btn.dataset.price;               openModal('modal-partial');             }));                    document.querySelectorAll('.js-token-request').forEach(btn => btn.addEventListener('click', async () => {               try {                 await api(`/api/token-requests/${btn.dataset.id}/${btn.dataset.action}/`, 'POST');                 notify('Статус обновлен');                 location.reload();               } catch (err) { notify(err.message, 'error'); }             }));             document.querySelectorAll('.js-label-request').forEach(btn => btn.addEventListener('click', async () => {               try {                 await api(`/api/emitter/label_requests/${btn.dataset.id}/${btn.dataset.action}/`, 'POST');                 notify('Заявка обновлена');                 location.reload();               } catch (err) { notify(err.message, 'error'); }             }));                    const logout = async () => {               try { await api('/api/session/logout/', 'POST'); } catch (_) {}               localStorage.removeItem('tockens_access');               location.href = '/';             };             document.getElementById('btn-logout').addEventListener('click', logout);             document.getElementById('btn-logout-secondary').addEventListener('click', logout);                    document.getElementById('btn-export').addEventListener('click', () => {               const rows = Array.from(document.querySelectorAll('#emissions-table tr')).map(tr =>                 Array.from(tr.children).map(td => `"${td.innerText.replace(/"/g,'""')}"`).join(',')               ).join('\\n');               const blob = new Blob([rows], { type: 'text/csv;charset=utf-8;' });               const url = URL.createObjectURL(blob);               const link = document.createElement('a');               link.href = url; link.download = `emissions_${Date.now()}.csv`; link.click(); URL.revokeObjectURL(url);             });                    const labels = JSON.parse('{{ analytics_labels|safe }}');             const values = JSON.parse('{{ analytics_values|safe }}');             const ctx = document.getElementById('chart-demand');             if (ctx && window.Chart) {               new Chart(ctx, {                 type: 'line',                 data: { labels, datasets:[{ data: values, borderColor:'#60a5fa', backgroundColor:'rgba(96,165,250,.15)', fill:true, tension:.35 }] },                 options: { plugins:{legend:{display:false}}, scales:{x:{ticks:{color:'#94a3b8'},grid:{color:'rgba(148,163,184,.2)'}},y:{ticks:{color:'#94a3b8'},grid:{color:'rgba(148,163,184,.1)'}}}}               });             }           });         </script>       </body>       </html>       
       ```
       
       ---
       
       ## Файл: `tokens\templates\tokens\landing.html`
       
       ```html
       {% load static %}
       <!doctype html>
       <html lang="ru">
       <head>
         <meta charset="utf-8">
         <meta name="viewport" content="width=device-width, initial-scale=1">
         <title>Tockens — инвестиционная платформа</title>
         <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">
         <style>
           :root {
             --bg: #050617;
             --card: #0d1134;
             --panel: #13183f;
             --text-main: #f6f7ff;
             --text-muted: rgba(255,255,255,0.72);
             --accent-primary: #6c63ff;
             --accent-secondary: #f85fea;
             --accent-tertiary: #4ce0b3;
           }
       
           * { box-sizing: border-box; }
       
           body {
             margin: 0;
             min-height: 100vh;
             background: radial-gradient(circle at top right, rgba(248,95,234,.25), transparent 35%), radial-gradient(circle at 15% 20%, rgba(108,99,255,.35), transparent 40%), var(--bg);
             font-family: 'Poppins', sans-serif;
             color: var(--text-main);
           }
       
           .layout {
             width: min(1200px, 100%);
             margin: 0 auto;
             padding: 32px clamp(16px, 5vw, 48px) 80px;
           }
       
           nav {
             display: flex;
             align-items: center;
             gap: 32px;
             padding: 18px 28px;
             border-radius: 30px;
             background: rgba(9,12,37,0.85);
             border: 1px solid rgba(255,255,255,0.05);
             backdrop-filter: blur(12px);
             margin-bottom: 48px;
           }
       
           nav .logo {
             font-weight: 600;
             letter-spacing: 0.3em;
             font-size: 15px;
           }
       
           nav ul {
             list-style: none;
             display: flex;
             gap: 24px;
             margin: 0;
             padding: 0;
             font-size: 14px;
           }
       
           nav a {
             color: var(--text-main);
             opacity: .8;
             text-decoration: none;
             transition: opacity .2s;
           }
       
           nav a:hover { opacity: 1; }
       
           .nav-actions {
             margin-left: auto;
             display: flex;
             gap: 12px;
           }
       
           button.nav-btn,
           .btn-ghost {
             border-radius: 999px;
             padding: 10px 22px;
             border: 1px solid rgba(255,255,255,0.25);
             background: transparent;
             color: var(--text-main);
             font-size: 14px;
             cursor: pointer;
           }
       
           main {
             display: flex;
             flex-direction: column;
             gap: 40px;
           }
       
           .hero {
             background: linear-gradient(135deg, rgba(108,99,255,.3), rgba(8,10,32,.8)), var(--card);
             border-radius: 36px;
             padding: clamp(24px, 6vw, 80px);
             display: grid;
             grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
             gap: 48px;
             position: relative;
             overflow: hidden;
           }
       
           .hero h1 {
             margin: 0 0 24px;
             font-size: clamp(34px, 5vw, 56px);
             letter-spacing: 0.08em;
           }
       
           .hero p {
             margin-bottom: 28px;
             color: var(--text-muted);
             line-height: 1.8;
           }
       
           .stats-panel {
             background: rgba(5,7,24,0.8);
             border-radius: 24px;
             padding: 24px;
             border: 1px solid rgba(255,255,255,0.08);
           }
       
           .stats-panel h3 {
             margin: 0 0 14px;
             letter-spacing: 0.2em;
             font-size: 13px;
             color: var(--accent-tertiary);
           }
       
           .stat-line {
             display: flex;
             justify-content: space-between;
             color: var(--text-muted);
             font-size: 14px;
             margin-bottom: 12px;
           }
       
           .btn-primary {
             display: inline-flex;
             align-items: center;
             padding: 14px 32px;
             border-radius: 999px;
             background: linear-gradient(120deg, var(--accent-primary), var(--accent-secondary));
             border: none;
             color: white;
             font-weight: 600;
             font-size: 15px;
             cursor: pointer;
             box-shadow: 0 16px 40px rgba(115, 84, 255, 0.45);
             text-decoration: none;
           }
       
           .btn-primary span { margin-left: 12px; font-size: 18px; }
       
           .info-grid {
             display: grid;
             grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
             gap: 24px;
           }
       
           .info-card {
             background: var(--panel);
             border-radius: 24px;
             padding: 24px;
             border: 1px solid rgba(255,255,255,0.08);
             min-height: 220px;
           }
       
           .info-card h3 {
             margin-top: 0;
             font-size: 14px;
             letter-spacing: 0.2em;
             color: var(--text-muted);
           }
       
           .feature-link {
             margin-top: 16px;
             display: inline-flex;
             align-items: center;
             gap: 8px;
             color: var(--accent-tertiary);
             text-decoration: none;
           }
       
           .floating-shapes {
             position: absolute;
             inset: 0;
             pointer-events: none;
           }
       
           .shape {
             position: absolute;
             width: 120px;
             height: 120px;
             background: linear-gradient(145deg, var(--accent-primary), var(--accent-tertiary));
             clip-path: polygon(50% 0, 0 100%, 100% 100%);
             opacity: .25;
           }
       
           .shape.one { top: 12%; right: 15%; }
           .shape.two { top: 60%; right: -4%; transform: rotate(-20deg); }
           .shape.three { bottom: 10%; left: 8%; }
       
           .modal-backdrop {
             position: fixed;
             inset: 0;
             background: rgba(8, 4, 20, 0.7);
             display: none;
             align-items: center;
             justify-content: center;
             z-index: 50;
             backdrop-filter: blur(6px);
           }
       
           .modal {
             width: min(460px, 90vw);
             background: linear-gradient(160deg, #1c0c36, #0c0620);
             border-radius: 28px;
             padding: 32px 36px;
             color: var(--text-main);
             box-shadow: 0 20px 60px rgba(0,0,0,0.6);
             position: relative;
           }
       
           .modal h2 {
             margin: 0 0 14px;
             letter-spacing: 0.12em;
             font-size: 20px;
           }
       
           .modal p {
             color: var(--text-muted);
             font-size: 15px;
             line-height: 1.6;
             margin-bottom: 28px;
           }
       
           .modal-actions {
             display: grid;
             gap: 12px;
           }
       
           .btn-secondary {
             border: 1px solid rgba(255,255,255,0.3);
             background: transparent;
             color: var(--text-main);
             padding: 12px 24px;
             border-radius: 999px;
             font-weight: 500;
             cursor: pointer;
             transition: border-color .2s, color .2s;
           }
       
           .modal-step { display: none; }
           .modal-step.active { display: block; }
       
           .form-group {
             display: flex;
             flex-direction: column;
             gap: 6px;
             margin-bottom: 14px;
           }
       
           .form-group label {
             font-size: 13px;
             letter-spacing: 0.08em;
             color: rgba(255,255,255,0.7);
           }
       
           .form-group input,
           .form-group select {
             padding: 12px 14px;
             border-radius: 16px;
             border: 1px solid rgba(255,255,255,0.18);
             background: rgba(255,255,255,0.04);
             color: var(--text-main);
             font-size: 15px;
             outline: none;
           }
       
           .form-group input:focus,
           .form-group select:focus {
             border-color: var(--accent-tertiary);
           }
       
           .form-group.select-wrapper {
             position: relative;
           }
       
           .form-group.select-wrapper select {
             appearance: none;
             background: rgba(255,255,255,0.08);
             border: 1px solid rgba(255,255,255,0.18);
             box-shadow: inset 0 0 0 1px rgba(255,255,255,0.03);
             transition: border-color .2s, box-shadow .2s;
           }
       
           .form-group.select-wrapper::after {
             content: '▾';
             position: absolute;
             right: 18px;
             bottom: 14px;
             pointer-events: none;
             color: rgba(255,255,255,0.6);
             font-size: 14px;
           }
       
           .form-group select:focus {
             box-shadow: 0 0 0 2px rgba(108,99,255,0.35);
           }
       
           .form-group select {
             background: linear-gradient(135deg, rgba(255,255,255,0.08), rgba(255,255,255,0.02));
             border: 1px solid rgba(255,255,255,0.25);
             color: #fdfdff;
             font-weight: 600;
             box-shadow: inset 0 0 0 1px rgba(255,255,255,0.05), 0 8px 25px rgba(0,0,0,0.25);
           }
       
           .form-group select option {
             color: #f3f4ff;
             background: #1d0a39;
             font-weight: 500;
           }
       
           .label-only {
             display: none;
           }
       
           .form-actions {
             display: flex;
             flex-wrap: wrap;
             gap: 12px;
             margin-top: 18px;
           }
       
           .btn-link {
             background: transparent;
             border: none;
             color: rgba(255,255,255,0.6);
             cursor: pointer;
             text-decoration: underline;
             padding: 0;
             font-size: 14px;
           }
       
           .message-box {
             margin-top: 10px;
             min-height: 20px;
             font-size: 13px;
             background: rgba(255,255,255,0.03);
             border: 1px solid rgba(255,255,255,0.08);
             border-radius: 12px;
             padding: 12px;
             word-break: break-all;
             display: flex;
             justify-content: space-between;
             align-items: center;
             gap: 12px;
           }
       
           .message-box button {             flex-shrink: 0;             border: none;             background: rgba(255,255,255,0.12);             color: var(--text-main);             padding: 6px 12px;             border-radius: 10px;             cursor: pointer;             font-size: 12px;             white-space: nowrap;           }                  .reset-card {             margin-top: 24px;             padding: 18px;             border-radius: 16px;             background: rgba(255,255,255,0.02);             border: 1px solid rgba(255,255,255,0.08);             display: flex;             flex-direction: column;             gap: 12px;           }                  .reset-card h3 {             margin: 0;             font-size: 18px;           }                  .reset-hint {             margin: 0;             font-size: 14px;             color: rgba(255,255,255,0.75);           }                  .reset-form {             display: grid;             grid-template-columns: repeat(auto-fit,minmax(220px,1fr));             gap: 12px;             align-items: flex-end;           }                  .reset-form label {             display: flex;             flex-direction: column;             gap: 6px;             font-size: 13px;             color: rgba(255,255,255,0.75);           }                  .reset-form input {             border-radius: 12px;             border: 1px solid rgba(255,255,255,0.15);             padding: 10px 12px;             background: rgba(255,255,255,0.04);             color: #fff;           }           .is-hidden {             display: none;           }       
           .modal-close {
             position: absolute;
             top: 14px;
             right: 18px;
             border: none;
             background: transparent;
             color: rgba(255,255,255,0.4);
             font-size: 20px;
             cursor: pointer;
           }
       
           @media (max-width: 900px) {
             nav { flex-wrap: wrap; border-radius: 24px; }
             .nav-actions { margin-left: 0; width: 100%; justify-content: center; }
           }
         </style>
       </head>
       <body>
         <div class="layout">
           <nav>
             <div class="logo">TOCKENS</div>             <ul>               <li><a href="{% url 'top-labels' %}">ТОП ЛЕЙБЛОВ</a></li>             </ul>             <div class="nav-actions">               <button class="nav-btn" id="nav-login" type="button">Войти</button>               <button class="btn-primary" id="nav-register" type="button">Регистрация</button>             </div>           </nav>
       
           <main>
             <section class="hero">
               <div>
                 <p style="letter-spacing:.4em;font-size:13px;color:rgba(255,255,255,.55);">DIGITAL ASSET PLATFORM</p>
                 <h1>Прозрачные инвестиции в токены</h1>
                 <p>
                   Эмитент формирует предложение, лейбл управляет ликвидностью, инвестор
                   следит за доходностью в реальном времени. Все операции защищены,
                   а API готов для дальнейшего фронтенда.
                 </p>
                 <button class="btn-primary" id="cta-open-modal" type="button">
                   Войти или зарегистрироваться <span>→</span>
                 </button>
               </div>
               <aside class="stats-panel">
                 <h3>ДАННЫЕ СИСТЕМЫ</h3>
                 <div class="stat-line"><span>Токенов под управлением</span><strong>12</strong></div>
                 <div class="stat-line"><span>Средняя доходность</span><strong>+14%</strong></div>
                 <div class="stat-line"><span>Инвесторов онлайн</span><strong>56</strong></div>
                 <div class="stat-line"><span>Объём выплат</span><strong>4.8 млн ₽</strong></div>
               </aside>
               <div class="floating-shapes" aria-hidden="true">
                 <div class="shape one"></div>
                 <div class="shape two"></div>
                 <div class="shape three"></div>
               </div>
             </section>
       
             <section class="info-grid">
               <article class="info-card" id="issuer">
                 <h3>ЭМИТЕНТ</h3>
                 <p>Управляйте выпуском, лимитами предложения и промышленной аналитикой. Поддерживаются Postgres‑процедуры для гарантий.</p>
                 <a class="feature-link" href="/api/dashboard/issuer/">Перейти в дашборд →</a>
               </article>
               <article class="info-card" id="label">
                 <h3>ЛЕЙБЛ</h3>
                 <p>Отслеживайте склад токенов, маржу и заявки инвесторов. Все сделки проводятся через REST endpoints.</p>
                 <a class="feature-link" href="/api/dashboard/label/">Перейти в дашборд →</a>
               </article>
               <article class="info-card" id="investor">
                 <h3>ИНВЕСТОР</h3>
                 <p>Портфель, дивиденды и история сделок доступны сразу после авторизации. Настройки темы и хоткеев сохраняются на сервере.</p>
                 <a class="feature-link" href="/api/dashboard/investor/">Перейти в дашборд →</a>
               </article>
               <article class="info-card">
                 <h3>ЛУЧШИЕ ЛЕЙБЛЫ</h3>
                 <p>Собрали рейтинг по популярности и прибыльности. Первые карточки получают дополнительный акцент.</p>
                 <a class="feature-link" href="{% url 'top-labels' %}">Смотреть рейтинг →</a>
               </article>
             </section>
           </main>
         </div>
       
         {% comment %} Модальное окно {% endcomment %}
         <div class="modal-backdrop" id="auth-modal">
           <div class="modal">
             <button class="modal-close" id="modal-close" aria-label="Закрыть">×</button>
             <h2>Присоединяйтесь</h2>
             <p>Выберите действие и заполните данные. Регистрация создаёт профиль ролей автоматически.</p>
             <div class="modal-step modal-step-choose active" id="modal-step-choose">
               <div class="modal-actions">
                 <button class="btn-primary" id="open-login">Авторизация (JWT)</button>
                 <button class="btn-secondary" id="open-register">Регистрация нового пользователя</button>
               </div>
             </div>
       
             <div class="modal-step" id="modal-step-login">
               <h2 style="margin-top:10px;">Авторизация</h2>
               <form id="login-form">
                 <div class="form-group">
                   <label for="login-username">Имя пользователя</label>
                   <input id="login-username" name="username" required>
                 </div>
                 <div class="form-group">
                   <label for="login-password">Пароль</label>
                   <input id="login-password" type="password" name="password" required>
                 </div>
                 <div class="form-actions">                   <button type="submit" class="btn-primary">Войти</button>                   <button type="button" class="btn-link" data-back>Назад</button>                 </div>                 <div class="form-actions">                   <button type="button" class="btn-secondary" id="reset-toggle" aria-expanded="false">Восстановить доступ</button>                 </div>                 <div class="message-box" id="login-message" style="display:none;">                   <span></span>                   <button type="button" id="copy-token">Копировать</button>                 </div>               </form>               <section class="reset-card is-hidden" id="reset-card">                 <h3>Восстановление доступа</h3>
                 <p class="reset-hint">Введите Telegram chat ID (бот: @GraphBotGleb_bot) и при желании новый пароль.</p>
                 <form id="reset-form" class="reset-form">
                   <label>                     Telegram chat ID                     <input type="text" name="telegram_chat_id" placeholder="Например: 123456789" required>                   </label>
                   <label>
                     Новый пароль (опционально)                     <input type="text" name="new_password" minlength="8">
                   </label>                   <button type="submit" class="btn-primary">Обновить пароль</button>                 </form>                 <div class="message-box" id="reset-message" style="display:none;">                   <span></span>                 </div>               </section>             </div>       
             <div class="modal-step" id="modal-step-register">
               <h2 style="margin-top:10px;">Регистрация</h2>
               <form id="register-form">
                 <div class="form-group">
                   <label for="register-username">Имя пользователя</label>
                   <input id="register-username" name="username" required>
                 </div>
                 <div class="form-group">
                   <label for="register-email">Email</label>
                   <input id="register-email" type="email" name="email">
                 </div>
                 <div class="form-group">
                   <label for="register-password">Пароль</label>
                   <input id="register-password" type="password" name="password" minlength="8" required>
                 </div>          <div class="form-group select-wrapper">
                   <label for="register-role">Роль</label>
                   <select id="register-role" name="role" required>
                     <option value="issuer">Эмитент</option>
                     <option value="label">Лейбл</option>
                     <option value="investor">Инвестор</option>
                   </select>
                 </div>
                 <div class="form-group label-only" id="label-name-group">
                   <label for="register-label-name">Название лейбла</label>
                   <input id="register-label-name" name="label_name" placeholder="Например, Aurora Music">
                 </div>
                 <div class="form-group label-only" id="label-token-group">
                   <label for="register-token-preview">Токен лейбла</label>
                   <input id="register-token-preview" name="token_name" placeholder="Будет сгенерирован автоматически" readonly>
                 </div>
       <div class="form-actions">
                   <button type="submit" class="btn-primary">Создать профиль</button>
                   <button type="button" class="btn-link" data-back>Назад</button>
                 </div>
                 <div class="message-box" id="register-message"></div>
               </form>
             </div>
           </div>
         </div>
       
         <script>
           const modal = document.getElementById('auth-modal');
           const openBtn = document.getElementById('cta-open-modal');
           const closeBtn = document.getElementById('modal-close');
           const navLogin = document.getElementById('nav-login');
           const navRegister = document.getElementById('nav-register');
           const navLogout = document.getElementById('nav-logout');
       
           function openModal(step) {
             modal.style.display = 'flex';
             if (step === 'login') setStep(stepLogin);
             else if (step === 'register') setStep(stepRegister);
             else setStep(stepChoose);
           }
       
           function closeModal() {
             modal.style.display = 'none';
           }
       
           const stepChoose = document.getElementById('modal-step-choose');
           const stepLogin = document.getElementById('modal-step-login');
           const stepRegister = document.getElementById('modal-step-register');
       
           const openLoginBtn = document.getElementById('open-login');
           const openRegisterBtn = document.getElementById('open-register');
       
               const loginForm = document.getElementById('login-form');           const resetForm = document.getElementById('reset-form');           const registerForm = document.getElementById('register-form');           const registerRoleSelect = document.getElementById('register-role');
           const labelOnlyFields = document.querySelectorAll('.label-only');
           const labelNameInput = document.getElementById('register-label-name');
           const tokenPreviewInput = document.getElementById('register-token-preview');
       
           function buildTokenName(labelName) {
             if (!labelName) { return ''; }
             return `${labelName.trim()}_token`;
           }
       
           function updateTokenPreview() {
             if (tokenPreviewInput) {
               tokenPreviewInput.value = buildTokenName(labelNameInput ? labelNameInput.value : '');
             }
           }
       
           function toggleLabelFields() {
             const isLabel = registerRoleSelect && registerRoleSelect.value === 'label';
             labelOnlyFields.forEach(node => {
               node.style.display = isLabel ? 'block' : 'none';
               node.style.flexDirection = isLabel ? 'column' : '';
             });
             if (isLabel) {
               updateTokenPreview();
             } else {
               if (labelNameInput) { labelNameInput.value = ''; }
               if (tokenPreviewInput) { tokenPreviewInput.value = ''; }
             }
           }
       
           if (registerRoleSelect) {
             registerRoleSelect.addEventListener('change', toggleLabelFields);
           }
           if (labelNameInput) {
             labelNameInput.addEventListener('input', updateTokenPreview);
           }
           toggleLabelFields();
       
       function normalizeRegisterError(data) {
             if (!data) { return 'Ошибка регистрации'; }
             if (typeof data === 'string') { return data; }
             if (data.detail) { return data.detail; }
             const keys = Object.keys(data);
             if (!keys.length) { return 'Ошибка регистрации'; }
             const field = keys[0];
             const val = Array.isArray(data[field]) ? data[field][0] : data[field];
             return `${field}: ${val}`;
           }
       
       
           function setStep(step) {             [stepChoose, stepLogin, stepRegister].forEach(el => el.classList.remove('active'));             step.classList.add('active');             if (step !== stepLogin) {               setResetVisible(false);             }           }       
           openBtn.addEventListener('click', () => openModal());
           navLogin.addEventListener('click', () => openModal('login'));
           navRegister.addEventListener('click', () => openModal('register'));
           if (navLogout) {
             navLogout.addEventListener('click', logoutSession);
           }
           closeBtn.addEventListener('click', () => {
             closeModal();
             setStep(stepChoose);
           });
       
           openLoginBtn.addEventListener('click', () => setStep(stepLogin));
           openRegisterBtn.addEventListener('click', () => setStep(stepRegister));
       
           document.querySelectorAll('[data-back]').forEach(btn => {
             btn.addEventListener('click', () => setStep(stepChoose));
           });
       
           const loginMessageBox = document.getElementById('login-message');           const loginMessageText = loginMessageBox.querySelector('span');           const copyTokenBtn = document.getElementById('copy-token');           const registerMessage = document.getElementById('register-message');           const resetMessageBox = document.getElementById('reset-message');           const resetMessageText = resetMessageBox ? resetMessageBox.querySelector('span') : null;           const resetCard = document.getElementById('reset-card');           const resetToggleBtn = document.getElementById('reset-toggle');                  function setResetVisible(isVisible) {             if (!resetCard || !resetToggleBtn) return;             if (isVisible) {               resetCard.classList.remove('is-hidden');               resetToggleBtn.setAttribute('aria-expanded', 'true');               resetToggleBtn.textContent = 'Скрыть восстановление';             } else {               resetCard.classList.add('is-hidden');               resetToggleBtn.setAttribute('aria-expanded', 'false');               resetToggleBtn.textContent = 'Восстановить доступ';             }           }                  if (resetToggleBtn) {             resetToggleBtn.addEventListener('click', () => {               const hidden = resetCard && resetCard.classList.contains('is-hidden');               setResetVisible(hidden);             });           }       
           loginForm.addEventListener('submit', async (event) => {
             event.preventDefault();
             loginMessageBox.style.display = 'flex';
             loginMessageBox.style.borderColor = 'rgba(255,255,255,0.08)';
             loginMessageText.textContent = 'Отправка...';
             copyTokenBtn.style.display = 'none';
             try {
               const response = await fetch('/api/auth/token/', {
                 method: 'POST',
                 headers: {'Content-Type': 'application/json'},
                 body: JSON.stringify({
                   username: loginForm.username.value,
                   password: loginForm.password.value
                 })
               });
               const data = await response.json();
               if (response.ok) {
                 let role = null;
                 try {
                   const profileResp = await fetch('/api/auth/me/', {
                     headers: { 'Authorization': `Bearer ${data.access}` }
                   });
                   const profile = profileResp.ok ? await profileResp.json() : {};
                   role = profile.role || null;
                 } catch (profileError) {
                   console.warn('profile fetch failed', profileError);
                 }
       
       
                 loginMessageBox.style.borderColor = '#4ce0b3';
                 if (role === 'issuer') {
                   loginMessageText.textContent = 'Вход выполнен. Перенаправляем...';
                   copyTokenBtn.style.display = 'none';
                 } else {
                   loginMessageText.textContent = data.access;
                   copyTokenBtn.style.display = 'inline-flex';
                   copyTokenBtn.onclick = () => {
                     navigator.clipboard.writeText(data.access || '');
                     copyTokenBtn.textContent = 'Скопировано';
                     setTimeout(() => copyTokenBtn.textContent = 'Копировать', 2000);
                   };
                   window.localStorage.setItem('accessToken', data.access);
                   document.cookie = `tockens_access=${data.access}; path=/; max-age=3600`;
                 }
       
                 const sessionResponse = await fetch('/api/session/login/', {
                   method: 'POST',
                   headers: {
                     'Content-Type': 'application/json',
                     'X-CSRFToken': getCookie('csrftoken')
                   },
                   body: JSON.stringify({
                     username: loginForm.username.value,
                     password: loginForm.password.value
                   }),
                   credentials: 'include'
                 });
                 try {
                   const sessionData = await sessionResponse.json();
                   if (sessionData && sessionData.role) {
                     role = sessionData.role;
                   }
                 } catch (sessionError) {
                   console.warn('session role parse failed', sessionError);
                 }
                 document.cookie = 'session_active=true; path=/; max-age=604800';
                 let target = '/';
                 const finalRole = role || 'investor';
                 if (finalRole === 'issuer') {
                   target = '/issuer/portal/';
                 } else if (finalRole === 'label') {
                   target = '/label/portal/';
                 } else if (finalRole === 'investor') {
                   target = '/investor/portal/';
                 }
                 setTimeout(() => { window.location.href = target; }, 800);
               } else {
                 loginMessageBox.style.borderColor = '#ff7d9e';
                 loginMessageText.textContent = data.detail || 'Ошибка авторизации';
                 copyTokenBtn.style.display = 'none';
               }
             } catch (error) {
               loginMessageBox.style.borderColor = '#ff7d9e';
               loginMessageText.textContent = 'Сеть недоступна';
               copyTokenBtn.style.display = 'none';
             }
           });
       
           if (resetForm && resetMessageBox && resetMessageText) {             resetForm.addEventListener('submit', async (event) => {               event.preventDefault();               resetMessageBox.style.display = 'flex';               resetMessageBox.style.borderColor = 'rgba(255,255,255,0.08)';               resetMessageText.textContent = 'Отправляем запрос...';               try {                 const response = await fetch('/api/auth/reset_password/', {                   method: 'POST',                   headers: {'Content-Type': 'application/json'},                   body: JSON.stringify({                     telegram_chat_id: resetForm.telegram_chat_id.value,                     ...(resetForm.new_password.value ? { new_password: resetForm.new_password.value } : {})                   })                 });                 const data = await response.json();                 if (!response.ok) {                   const detail = typeof data === 'object' && data                     ? data.detail || Object.values(data)[0]                     : null;                   throw new Error(detail || 'Не удалось обновить пароль');                 }                 resetMessageBox.style.borderColor = '#4ce0b3';                 resetMessageText.textContent = data.detail || 'Пароль обновлён';                 resetForm.reset();               } catch (resetError) {                 resetMessageBox.style.borderColor = '#ff7d9e';                 resetMessageText.textContent = resetError.message || 'Ошибка сети';               }             });           }                  registerForm.addEventListener('submit', async (event) => {             event.preventDefault();
             registerMessage.style.display = 'block';
             registerMessage.style.color = 'rgba(255,255,255,0.75)';
             registerMessage.textContent = 'Пробуем зарегистрировать...';
             try {
               const payload = {
                 username: registerForm.username.value,
                 password: registerForm.password.value,
                 email: registerForm.email.value,
                 role: registerForm.role.value
               };
               if (payload.role === 'label') {
                 const labelName = (labelNameInput ? labelNameInput.value : '').trim();
                 if (!labelName) {
                   registerMessage.style.color = '#ff7d9e';
                   registerMessage.textContent = 'Введите название лейбла';
                   return;
                 }
                 payload.label_name = labelName;
               }
               const response = await fetch('/api/auth/register/', {
                 method: 'POST',
                 headers: {
                   'Content-Type': 'application/json',
                   'X-CSRFToken': getCookie('csrftoken'),
                 },
                 credentials: 'include',
                 body: JSON.stringify(payload)
               });
               const data = await response.json();
               if (response.ok) {
                 registerMessage.style.color = '#4ce0b3';
                 registerMessage.textContent = 'Профиль создан. Авторизуйтесь для входа.';
                 if (payload.role === 'label') {
                   try {
                     window.localStorage.setItem('tockens:lastLabelRegistration', String(Date.now()));
                   } catch (storageError) {
                     console.warn('label sync storage error', storageError);
                   }
                 }
                 registerForm.reset();
                 toggleLabelFields();
               } else {
                 registerMessage.style.color = '#ff7d9e';
                 registerMessage.textContent = normalizeRegisterError(data);
               }
             } catch (error) {
               registerMessage.style.color = '#ff7d9e';
               registerMessage.textContent = 'Сбой регистрации';
             }
           });
       function getCookie(name) {
             let cookieValue = null;
             if (document.cookie && document.cookie !== '') {
               const cookies = document.cookie.split(';');
               for (let i = 0; i < cookies.length; i++) {
                 const cookie = cookies[i].trim();
                 if (cookie.substring(0, name.length + 1) === (name + '=')) {
                   cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                   break;
                 }
               }
             }
             return cookieValue;
           }
       
           modal.addEventListener('click', (event) => {
             if (event.target === modal) {
               closeModal();
               setStep(stepChoose);
             }
           });
       
           async function logoutSession() {
             try {
               await fetch('/api/session/logout/', {
                 method: 'POST',
                 headers: { 'X-CSRFToken': getCookie('csrftoken') },
                 credentials: 'include'
               });
             } catch (error) {
               console.error(error);
             } finally {
               window.localStorage.removeItem('accessToken');
               document.cookie = 'tockens_access=; path=/; Max-Age=0';
               document.cookie = 'session_active=; path=/; Max-Age=0';
               window.location.href = '/';
             }
           }
         </script>
       </body>
       </html>
       
       ```
       
       ---
       
       ## Файл: `tokens\templates\tokens\swagger_docs.html`
       
       ```html
       <!doctype html>       <html lang="en">       <head>         <meta charset="utf-8">         <meta name="viewport" content="width=device-width, initial-scale=1">         <title>API Docs</title>         <link rel="stylesheet" href="https://unpkg.com/swagger-ui-dist@5/swagger-ui.css">         <style>           html, body { margin: 0; padding: 0; height: 100%; }           #swagger-ui { height: 100%; }         </style>       </head>       <body>         <div id="swagger-ui"></div>         <script src="https://unpkg.com/swagger-ui-dist@5/swagger-ui-bundle.js"></script>         <script>           window.onload = function () {             window.ui = SwaggerUIBundle({               url: "/api/schema/",               dom_id: "#swagger-ui",               deepLinking: true,               presets: [SwaggerUIBundle.presets.apis],             });           };         </script>       </body>       </html>       
       ```
       
       ---
       
       ## Файл: `tokens\templates\tokens\top_labels.html`
       
       ```html
       {% load static %}       <!doctype html>       <html lang="ru">       <head>         <meta charset="utf-8">         <title>Популярные лейблы</title>         <meta name="viewport" content="width=device-width, initial-scale=1">         <link href="https://fonts.googleapis.com/css2?family=Poppins:wght@300;400;500;600&display=swap" rel="stylesheet">         <style>           :root {             --bg: #0b0520;             --card: #140836;             --text: #f0f4ff;             --muted: rgba(255,255,255,0.65);             --accent: #6c63ff;             --accent-soft: #f85fea;           }           body {             margin: 0;             font-family: 'Poppins', sans-serif;             background: radial-gradient(circle at top left, rgba(108,99,255,.25), transparent 40%), var(--bg);             color: var(--text);             min-height: 100vh;             padding: 32px 20px 60px;           }           header {             display: flex;             justify-content: space-between;             align-items: center;             margin-bottom: 48px;           }           header a {             color: var(--muted);             text-decoration: none;             margin-right: 24px;             font-size: 14px;             letter-spacing: 0.08em;           }           header .actions {             display: flex;             gap: 12px;           }           .btn {             border-radius: 999px;             padding: 10px 22px;             border: 1px solid rgba(255,255,255,0.3);             background: transparent;             color: var(--text);             text-decoration: none;             font-size: 14px;           }           .btn-primary {             background: linear-gradient(120deg, var(--accent), var(--accent-soft));             border: none;             color: white;             box-shadow: 0 10px 30px rgba(108,99,255,0.4);           }           h1 {             margin: 0 0 8px;             font-size: clamp(32px, 5vw, 48px);             letter-spacing: 0.08em;           }           p.subhead {             margin: 0 0 32px;             color: var(--muted);           }           .grid {             display: grid;             grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));             gap: 24px;           }           .card {             background: var(--card);             border-radius: 24px;             padding: 24px;             position: relative;             overflow: hidden;             border: 1px solid rgba(255,255,255,0.04);             box-shadow: 0 20px 40px rgba(6,2,20,0.6);             display: flex;             flex-direction: column;             gap: 18px;           }           .card.top {             grid-column: span 2;             min-height: 260px;             background: linear-gradient(145deg, rgba(108,99,255,0.25), rgba(248,95,234,0.18)), var(--card);           }           .avatar {             width: 72px;             height: 72px;             border-radius: 24px;             background: rgba(255,255,255,0.08);             display: flex;             align-items: center;             justify-content: center;             font-size: 28px;             font-weight: 600;           }           .avatar img {             width: 100%;             height: 100%;             object-fit: cover;             border-radius: 24px;           }           .label-name {             font-size: 22px;             font-weight: 600;           }           .stats {             display: flex;             flex-wrap: wrap;             gap: 12px 24px;             color: var(--muted);             font-size: 14px;           }           .rank-badge {             position: absolute;             top: 20px;             right: 24px;             font-size: 13px;             letter-spacing: 0.2em;             color: rgba(255,255,255,0.4);           }           @media(max-width: 720px) {             .card.top { grid-column: span 1; }             header { flex-direction: column; gap: 16px; }             header a { margin-right: 0; }           }         </style>       </head>       <body>         <header>           <div>             <a href="/">← На главную</a>             <a href="#top">ТОП ЛЕЙБЛЫ</a>           </div>           <div class="actions">             <a class="btn" href="/api/auth/token/">Войти</a>             <a class="btn btn-primary" href="/api/auth/register/">Регистрация</a>           </div>         </header>                <main id="top">           <h1>Популярные и прибыльные лейблы</h1>
           <p class="subhead">Подборка по метрикам популярности и прибыльности. Первые карточки занимают лидеры рейтинга.</p>
           <div class="grid">
             {% for label in labels %}
               <article class="card {% if forloop.counter <= 2 %}top{% endif %}">
                 <div class="rank-badge">#{{ forloop.counter }}</div>                 <div class="avatar">                   {% if label.avatar_url %}                     <img src="{{ label.avatar_url }}" alt="{{ label.name }}">                   {% else %}                     {{ label.name|slice:":2"|upper }}                   {% endif %}                 </div>                 <div class="label-name">{{ label.name }}</div>                 <div class="stats">                   <span>Популярность: {{ label.popularity_score }}</span>                   <span>Прибыльность: {{ label.profitability_score }}</span>                   <span>Баланс: {{ label.cash_balance }}</span>                 </div>               </article>             {% empty %}               <p>Лейблы ещё не добавлены.</p>             {% endfor %}           </div>         </main>       </body>       </html>       
       ```
       
       ---
       
       ## Файл: `tokens\tests.py`
       
       ```py
       import json
       from django.test import TestCase
       from decimal import Decimal
       from io import BytesIO
       from django.contrib.auth.models import User
       from django.utils import timezone
       from rest_framework.test import APIClient
       from rest_framework_simplejwt.tokens import RefreshToken       from django.core.files.uploadedfile import SimpleUploadedFile       from .models import (           Issuer,
           Token,
           Label,
           Investor,
           Holding,
           UserProfile,
           DividendSchedule,
           DividendPayout,       )                     class AdminBackupRestoreTests(TestCase):           def setUp(self):               self.superuser = User.objects.create_superuser(                   username='admin',                   email='admin@example.com',                   password='adminpass123',               )               self.client.force_login(self.superuser)                  def test_backup_restore_admin_page_available(self):               res = self.client.get('/admin/maintenance/backup-restore/')               self.assertEqual(res.status_code, 200)               self.assertContains(res, 'Backup and restore')                  def test_backup_download_from_admin_page(self):               res = self.client.post('/admin/maintenance/backup-restore/', {'action': 'backup'})               self.assertEqual(res.status_code, 200)               self.assertIn('application/json', res['Content-Type'])               self.assertIn('attachment; filename="backup_', res['Content-Disposition'])                  def test_audit_log_admin_page_available(self):               res = self.client.get('/admin/maintenance/audit-log/')               self.assertEqual(res.status_code, 200)               self.assertContains(res, 'Audit log')               self.assertNotContains(res, 'Cannot read audit log')                     class APIRoleTests(TestCase):           def setUp(self):
               # create domain objects
               self.issuer = Issuer.objects.create(name='ACME', cash_balance=Decimal('0'))
               self.label = Label.objects.create(name='LabelCo', cash_balance=Decimal('10000'))
               self.investor = Investor.objects.create(name='Alice', cash_balance=Decimal('5000'))
               self.token = Token.objects.create(issuer=self.issuer, name='TestToken', symbol='TT', max_supply=Decimal('1000000'), price=Decimal('10'))
               self.label.primary_token = self.token
               self.label.save(update_fields=['primary_token'])
       
               # create users and profiles
               self.issuer_user = User.objects.create_user('issuer1', password='pass')
               self.label_user = User.objects.create_user('label1', password='pass')
               self.investor_user = User.objects.create_user('investor1', password='pass')
       
               UserProfile.objects.create(user=self.issuer_user, role=UserProfile.ROLE_ISSUER, issuer=self.issuer)
               UserProfile.objects.create(user=self.label_user, role=UserProfile.ROLE_LABEL, label=self.label)
               UserProfile.objects.create(user=self.investor_user, role=UserProfile.ROLE_INVESTOR, investor=self.investor)
       
               # API clients
               self.issuer_client = APIClient()
               self.label_client = APIClient()
               self.investor_client = APIClient()
       
               # obtain tokens
               def auth_client(user, client):
                   refresh = RefreshToken.for_user(user)
                   client.credentials(HTTP_AUTHORIZATION=f'Bearer {refresh.access_token}')
       
               auth_client(self.issuer_user, self.issuer_client)
               auth_client(self.label_user, self.label_client)
               auth_client(self.investor_user, self.investor_client)
       
           def test_end_to_end_flow(self):
               # issuer sells 200 tokens to label via API
               res = self.issuer_client.post(f'/api/issuers/{self.issuer.id}/sell_to_label/', {
                   'token_id': self.token.id,
                   'label_id': self.label.id,
                   'quantity': '200',
                   'price_per_unit': '10'
               }, format='json')
               self.assertEqual(res.status_code, 200)
       
               # label sells 50 to investor via API
               res2 = self.label_client.post(f'/api/labels/{self.label.id}/sell_to_investor/', {
                   'token_id': self.token.id,
                   'investor_id': self.investor.id,
                   'quantity': '50',
                   'price_per_unit': '20'
               }, format='json')
               self.assertEqual(res2.status_code, 200)
       
               # investor portfolio
               res3 = self.investor_client.get(f'/api/investors/{self.investor.id}/portfolio/')
               self.assertEqual(res3.status_code, 200)
               data = res3.json()
               self.assertIn('portfolio_value', data)
       
           def test_user_preferences_flow(self):
               payload = {                   'theme': 'dark',                   'date_format': 'YYYY-MM-DD',                   'time_format': '12h',                   'number_format': '1,234.56',                   'page_size': 40,                   'default_currency': 'EUR',                   'hotkeys': {'refresh': 'Ctrl+R'},
                   'saved_filters': {'token': self.token.id},
               }
               res = self.investor_client.post('/api/user-preferences/', payload, format='json')
               self.assertEqual(res.status_code, 201)
               pref_id = res.data['id']
               res_get = self.investor_client.get('/api/user-preferences/')
               self.assertEqual(res_get.status_code, 200)
               self.assertEqual(res_get.data['results'][0]['id'], pref_id)
       
           def test_token_order_creation(self):
               payload = {
                   'token': self.token.id,
                   'label': self.label.id,
                   'investor': self.investor.id,
                   'order_type': 'INVESTOR_PURCHASE',
                   'status': 'NEW',
                   'quantity': '5',
                   'price_per_unit': '12',
               }
               res = self.investor_client.post('/api/orders/', payload, format='json')
               self.assertEqual(res.status_code, 201)
               self.assertEqual(res.data['order_type'], 'INVESTOR_PURCHASE')
       
           def test_dividend_schedule_execute_endpoint(self):
               Holding.objects.create(token=self.token, investor=self.investor, quantity=Decimal('10'))
               self.token.price = Decimal('10')
               self.token.save(update_fields=['price'])
               schedule = DividendSchedule.objects.create(
                   token=self.token,
                   percentage=Decimal('10'),
                   scheduled_for=timezone.now(),
                   created_by=self.issuer_user,
               )
               res = self.issuer_client.post(f'/api/dividend-schedules/{schedule.id}/execute/')
               self.assertEqual(res.status_code, 200)
               schedule.refresh_from_db()
               self.assertEqual(schedule.status, DividendSchedule.STATUS_EXECUTED)
               payout_exists = DividendPayout.objects.filter(schedule=schedule, investor=self.investor).exists()
               self.assertTrue(payout_exists)
       
           def test_landing_page_available(self):
               res = self.client.get('/')
               self.assertContains(res, 'TOCKENS', status_code=200)
       
           def test_top_labels_page_sorts_by_scores(self):
               self.label.popularity_score = Decimal('9.5')
               self.label.profitability_score = Decimal('8.1')
               self.label.save()
               label2 = Label.objects.create(name='Beta', cash_balance=Decimal('2000'), popularity_score=Decimal('5'), profitability_score=Decimal('9'))
               res = self.client.get('/labels/top/')
               self.assertEqual(res.status_code, 200)
               labels = list(res.context['labels'])
               self.assertEqual(labels[0].name, 'LabelCo')
               self.assertIn('LabelCo', res.content.decode('utf-8'))
       
           def test_investor_portal_requires_login(self):
               res = self.client.get('/investor/portal/')
               self.assertEqual(res.status_code, 302)
       
           def test_investor_portal_for_investor_user(self):
               self.client.force_login(self.investor_user)
               res = self.client.get('/investor/portal/')
               self.assertEqual(res.status_code, 200)
               self.assertIn('investor-logout', res.content.decode('utf-8'))
       
           def test_investor_withdraw_endpoint(self):
               self.client.force_login(self.investor_user)
               self.investor.cash_balance = Decimal('1000')
               self.investor.save()
               payload = json.dumps({'amount': '100'})
               res = self.client.post('/api/investor/withdraw/', payload, content_type='application/json')
               self.assertEqual(res.status_code, 200)
       
           def test_issuer_portal_requires_login(self):
               res = self.client.get('/issuer/portal/')
               self.assertEqual(res.status_code, 302)
       
           def test_issuer_portal_access(self):
               self.client.force_login(self.issuer_user)
               res = self.client.get('/issuer/portal/')
               self.assertEqual(res.status_code, 200)
               self.assertIn('btn-logout', res.content.decode('utf-8'))
       
           def test_rbac_label_cannot_access_issuer_base_index(self):
               res = self.label_client.get('/api/emitter/base_index/')
               self.assertIn(res.status_code, (403, 404))
       
           def test_investor_roi_period_and_csv_export(self):
               # create payout in range
               from .models import Payout
               Payout.objects.create(
                   token=self.token,
                   investor=self.investor,
                   amount=Decimal('10'),
                   percent=Decimal('5'),
                   payout_sum=Decimal('10'),
               )
               res = self.investor_client.get('/api/investor/roi/?date_from=2000-01-01&date_to=2100-01-01')
               self.assertEqual(res.status_code, 200)
               self.assertIn('roi', res.json())
       
               csv_res = self.investor_client.get('/api/investor/roi/?export=csv')
               self.assertEqual(csv_res.status_code, 200)
               self.assertIn('text/csv', csv_res['Content-Type'])
       
           def test_label_index_csv_export(self):
               # create at least one sale to have index points
               self.issuer_client.post(
                   f'/api/issuers/{self.issuer.id}/sell_to_label/',
                   {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '50', 'price_per_unit': '10'},
                   format='json'
               )
               self.label_client.post(
                   f'/api/labels/{self.label.id}/sell_to_investor/',
                   {'token_id': self.token.id, 'investor_id': self.investor.id, 'quantity': '10', 'price_per_unit': '12'},
                   format='json'
               )
               res = self.label_client.get('/api/label/index/?export=csv')
               self.assertEqual(res.status_code, 200)
               self.assertIn('text/csv', res['Content-Type'])
       
           def test_label_deals_import_export_integration(self):
               # issuer -> label to create inventory for label import operation
               self.issuer_client.post(
                   f'/api/issuers/{self.issuer.id}/sell_to_label/',
                   {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '100', 'price_per_unit': '10'},
                   format='json'
               )
       
               csv_content = "token_id,investor_id,amount,price_per_token\n{},{},{},{}\n".format(
                   self.token.id, self.investor.id, '5', '11'
               )
               upload = SimpleUploadedFile('import.csv', csv_content.encode('utf-8'), content_type='text/csv')
               import_res = self.label_client.post('/api/label/deals/import/', {'file': upload}, format='multipart')
               self.assertEqual(import_res.status_code, 200)
               self.assertGreaterEqual(import_res.json().get('imported', 0), 1)
       
               export_res = self.label_client.get('/api/label/deals/export/')
               self.assertEqual(export_res.status_code, 200)
               self.assertIn('text/csv', export_res['Content-Type'])
       
           def test_sql_injection_like_payload_is_handled(self):
               # endpoint expects decimal amount; injection-like string must fail gracefully
               self.client.force_login(self.investor_user)
               payload = json.dumps({'amount': "1; DROP TABLE tokens_token;--"})
               res = self.client.post('/api/investor/withdraw/', payload, content_type='application/json')
               self.assertIn(res.status_code, (400, 422))
               # ensure token table still queryable
               self.assertTrue(Token.objects.filter(id=self.token.id).exists())
       
           def test_payment_reference_is_masked_in_orders_api(self):
               payload = {
                   'token': self.token.id,
                   'label': self.label.id,
                   'investor': self.investor.id,
                   'order_type': 'INVESTOR_PURCHASE',
                   'status': 'NEW',
                   'quantity': '3',
                   'price_per_unit': '15',
                   'payment_reference': 'CARD-1234567890',
               }
               create_res = self.investor_client.post('/api/orders/', payload, format='json')
               self.assertEqual(create_res.status_code, 201)
               list_res = self.investor_client.get('/api/orders/')
               self.assertEqual(list_res.status_code, 200)
               results = list_res.json().get('results', [])
               self.assertTrue(results)
               self.assertNotEqual(results[0].get('payment_reference'), 'CARD-1234567890')
       
           def test_emitter_base_index_csv_export(self):               self.issuer_client.post(                   f'/api/issuers/{self.issuer.id}/sell_to_label/',                   {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '30', 'price_per_unit': '10'},                   format='json'
               )
               res = self.issuer_client.get('/api/emitter/base_index/?date_from=2000-01-01&date_to=2100-01-01&export=csv')               self.assertEqual(res.status_code, 200)               self.assertIn('text/csv', res['Content-Type'])                  def test_investor_sees_label_token_display_name(self):               self.label.token_display_name = 'Мой токен лейбла'               self.label.save(update_fields=['token_display_name'])               self.client.force_login(self.investor_user)               res = self.client.get(f'/api/investor/labels/{self.label.id}/tokens/')               self.assertEqual(res.status_code, 200)               tokens = res.json().get('tokens', [])               self.assertTrue(tokens)               self.assertEqual(tokens[0]['name'], 'Мой токен лейбла')                  def test_sell_to_investor_rejects_when_investor_has_no_funds(self):               self.issuer_client.post(                   f'/api/issuers/{self.issuer.id}/sell_to_label/',                   {'token_id': self.token.id, 'label_id': self.label.id, 'quantity': '20', 'price_per_unit': '10'},                   format='json'
               )
               self.investor.cash_balance = Decimal('0')
               self.investor.save(update_fields=['cash_balance'])
               before_qty = Holding.objects.get(token=self.token, label=self.label).quantity
               res = self.label_client.post(
                   f'/api/labels/{self.label.id}/sell_to_investor/',
                   {'token_id': self.token.id, 'investor_id': self.investor.id, 'quantity': '5', 'price_per_unit': '12'},
                   format='json'
               )
               self.assertEqual(res.status_code, 400)
               after_qty = Holding.objects.get(token=self.token, label=self.label).quantity
               self.assertEqual(before_qty, after_qty)
       
       ```
       
       ---
       
       ## Файл: `tokens\urls.py`
       
       ```py
       from django.urls import path, include       from rest_framework.routers import DefaultRouter       from rest_framework.permissions import AllowAny       from rest_framework import renderers       from rest_framework.schemas import get_schema_view       from . import views       from rest_framework_simplejwt.views import (           TokenRefreshView,       )       
       router = DefaultRouter()
       router.register(r'tokens', views.TokenViewSet)
       router.register(r'issuers', views.IssuerViewSet)
       router.register(r'labels', views.LabelViewSet)
       router.register(r'investors', views.InvestorViewSet)
       router.register(r'holdings', views.HoldingViewSet)       router.register(r'transactions', views.TransactionViewSet)       router.register(r'price-history', views.PriceHistoryViewSet)       router.register(r'emissions', views.EmissionViewSet)       router.register(r'deals-emitter-label', views.DealEmitterLabelViewSet)       router.register(r'deals-label-investor', views.DealLabelInvestorViewSet)       router.register(r'label-balances', views.LabelBalanceViewSet)       router.register(r'investor-balances', views.InvestorBalanceViewSet)       router.register(r'payouts', views.PayoutViewSet)       router.register(r'user-profiles', views.UserProfileViewSet)       router.register(r'user-preferences', views.UserPreferenceViewSet, basename='user-preferences')       router.register(r'orders', views.TokenOrderViewSet)       router.register(r'dividend-schedules', views.DividendScheduleViewSet)       router.register(r'dividend-payouts', views.DividendPayoutViewSet)       router.register(r'analytics-snapshots', views.AnalyticsSnapshotViewSet)       router.register(r'announcements', views.AnnouncementViewSet, basename='announcements')       router.register(r'token-requests', views.TokenCreationRequestViewSet, basename='token-requests')              schema_view = get_schema_view(           title='Tockens API',           description='Auto-generated API schema',           version='1.0.0',           permission_classes=[AllowAny],           renderer_classes=[renderers.JSONOpenAPIRenderer],       )              urlpatterns = [           path('', include(router.urls)),           path('session/login/', views.SessionLoginView.as_view(), name='session_login'),           path('session/logout/', views.SessionLogoutView.as_view(), name='session_logout'),           path('investor/withdraw/', views.InvestorWithdrawView.as_view(), name='investor_withdraw'),           path('auth/register/', views.RegisterView.as_view(), name='register'),           path('auth/reset_password/', views.PasswordResetView.as_view(), name='password_reset'),           path('auth/me/', views.MeView.as_view(), name='me'),           path('dashboard/issuer/', views.IssuerDashboard.as_view(), name='dashboard_issuer'),
           path('dashboard/label/', views.LabelDashboard.as_view(), name='dashboard_label'),
           path('dashboard/investor/', views.InvestorDashboard.as_view(), name='dashboard_investor'),           path('auth/token/', views.UsernameOrEmailTokenObtainPairView.as_view(), name='token_obtain_pair'),           path('auth/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),           path('emitter/base_index/', views.BaseIndexView.as_view(), name='emitter_base_index'),           path('emitter/label_indexes/', views.LabelIndexView.as_view(), name='emitter_label_indexes'),           path('emitter/tokens/', views.EmitterTokenListView.as_view(), name='emitter_tokens'),           path('emitter/tokens/create/', views.EmitterTokenCreateView.as_view(), name='emitter_token_create'),           path('emitter/deals/', views.EmitterDealView.as_view(), name='emitter_deal'),           path('label/stats/', views.LabelStatsView.as_view(), name='label_stats'),           path('label/tokens/', views.LabelTokensView.as_view(), name='label_tokens'),           path('label/buy/', views.LabelBuyView.as_view(), name='label_buy'),           path('label/requests/send/', views.LabelRequestCreateView.as_view(), name='label_request_create'),           path('label/requests/', views.LabelRequestListView.as_view(), name='label_requests'),           path('label/requests/<int:pk>/<str:action>/', views.LabelRequestActionView.as_view(), name='label_request_action'),           path('label/demand/recommendation/', views.LabelDemandRecommendationView.as_view(), name='label_demand_recommendation'),           path('label/wallet/deposit/', views.LabelWalletDepositView.as_view(), name='label_wallet_deposit'),           path('label/investor_requests/', views.LabelInvestorRequestListView.as_view(), name='label_investor_requests'),           path('label/investor_requests/<int:pk>/<str:action>/', views.LabelInvestorRequestActionView.as_view(), name='label_investor_request_action'),           path('label/balances/', views.LabelBalanceView.as_view(), name='label_balances'),           path('label/deals/create/', views.LabelDealCreateView.as_view(), name='label_deal_create'),           path('label/deals/', views.LabelDealsView.as_view(), name='label_deals'),           path('label/deals/export/', views.LabelDealsExportView.as_view(), name='label_deals_export'),           path('label/deals/import/', views.LabelDealsImportView.as_view(), name='label_deals_import'),           path('label/index/', views.LabelIndexDataView.as_view(), name='label_index'),           path('label/history/', views.LabelHistoryView.as_view(), name='label_history'),           path('label/news/', views.LabelNewsView.as_view(), name='label_news'),           path('label/profile/update/', views.LabelProfileUpdateView.as_view(), name='label_profile_update'),           path('label/profit/', views.LabelProfitView.as_view(), name='label_profit'),           path('emitter/label_requests/', views.EmitterLabelRequestListView.as_view(), name='emitter_label_requests'),           path('emitter/label_requests/pending_count/', views.EmitterLabelRequestCounterView.as_view(), name='emitter_label_requests_count'),           path('emitter/label_requests/<int:pk>/<str:action>/', views.EmitterLabelRequestActionView.as_view(), name='emitter_label_request_action'),           path('investor/requests/', views.InvestorRequestCreateView.as_view(), name='investor_request_create'),           path('investor/requests/list/', views.InvestorRequestListView.as_view(), name='investor_request_list'),           path('investor/requests/<int:pk>/execute/', views.InvestorRequestExecuteView.as_view(), name='investor_request_execute'),           path('investor/labels/', views.InvestorLabelsListView.as_view(), name='investor_labels_list'),           path('investor/labels/<int:label_id>/tokens/', views.InvestorLabelTokensView.as_view(), name='investor_label_tokens'),           path('investor/portfolio/', views.InvestorPortfolioView.as_view(), name='investor_portfolio'),           path('investor/payouts/', views.InvestorPayoutsView.as_view(), name='investor_payouts'),           path('investor/roi/', views.InvestorROIView.as_view(), name='investor_roi'),           path('schema/', schema_view, name='openapi_schema'),           path('openapi.yaml', views.OpenAPISpecView.as_view(), name='openapi_spec'),           path('docs/', views.SwaggerDocsView.as_view(), name='swagger_docs'),       ]       
       ```
       
       ---
       
       ## Файл: `tokens\utils.py`
       
       ```py
       import json       import logging       from urllib import request       from urllib.error import URLError              from .models import Issuer              logger = logging.getLogger(__name__)                     def get_primary_issuer():           issuer = Issuer.objects.order_by('id').first()           if issuer is None:               issuer = Issuer.objects.create(name='Primary Issuer')           return issuer                     def send_telegram_message(bot_token, chat_id, text):           if not bot_token or not chat_id:               return False                  url = f"https://api.telegram.org/bot{bot_token}/sendMessage"           payload = json.dumps({               'chat_id': str(chat_id),               'text': text,           }).encode('utf-8')           req = request.Request(               url=url,               data=payload,               headers={'Content-Type': 'application/json'},               method='POST',           )           try:               with request.urlopen(req, timeout=8) as resp:                   return 200 <= resp.status < 300           except URLError as exc:               logger.warning('Telegram message send failed: %s', exc)               return False       
       
       ```
       
       ---
       
       ## Файл: `tokens\views.py`
       
       ```py
       import csv
       import io
       import json
       import logging
       from pathlib import Path
       from decimal import Decimal
       from datetime import datetime
       
       from django.utils import timezone       from django.conf import settings       from django.contrib.auth import authenticate, login, logout       from django.contrib.auth.mixins import LoginRequiredMixin
       from django.core.exceptions import PermissionDenied
       from django.utils.decorators import method_decorator
       from django.views.decorators.csrf import csrf_exempt
       from django.db import models, transaction
       from django.http import HttpResponse, FileResponse
       from rest_framework import viewsets, status
       from rest_framework.decorators import action
       from rest_framework.response import Response
       from rest_framework.views import APIView       from rest_framework.authentication import SessionAuthentication, BasicAuthentication       from django.shortcuts import get_object_or_404       from django.views.generic import TemplateView       from rest_framework_simplejwt.views import TokenObtainPairView       
       from .models import (
           Issuer,
           Token,
           Label,
           Investor,
           Holding,
           Transaction,
           PriceHistory,
           UserProfile,
           UserPreference,
           TokenOrder,
           DividendSchedule,
           DividendPayout,
           AnalyticsSnapshot,
           Announcement,
           TokenCreationRequest,
           Emission,
           DealEmitterLabel,
           DealLabelInvestor,
           LabelBalance,
           InvestorBalance,
           Payout,
       )
       from .serializers import (           IssuerSerializer, TokenSerializer, LabelSerializer, InvestorSerializer,           HoldingSerializer, TransactionSerializer, PriceHistorySerializer,           IssuerSellSerializer, LabelSellSerializer, UserPreferenceSerializer,
           TokenOrderSerializer, DividendScheduleSerializer, DividendPayoutSerializer,
           AnalyticsSnapshotSerializer, AnnouncementSerializer, TokenCreationRequestSerializer,
           LabelTokenSerializer, LabelPurchaseSerializer, LabelOrderSerializer,
           LabelDealSerializer, LabelHistorySerializer, LabelProfileSerializer,
           InvestorPurchaseSerializer, TokenCreateSerializer, EmitterDealSerializer,
           LabelSaleSerializer, LabelBalanceSerializer, InvestorBalanceSerializer,           EmissionSerializer, DealEmitterLabelSerializer, DealLabelInvestorSerializer, PayoutSerializer,           LabelInvestorOrderSerializer, InvestorOrderSerializer, EmitterLabelOrderSerializer,           UsernameOrEmailTokenObtainPairSerializer,       )       from .permissions import IsIssuer, IsLabel, IsInvestor       from .utils import send_telegram_message       from rest_framework.views import APIView       from rest_framework.permissions import AllowAny, IsAuthenticated
       from .serializers import UserSerializer, UserProfileSerializer, RegistrationSerializer, PasswordResetSerializer       
       from django.contrib.auth.models import User
       
       logger = logging.getLogger(__name__)                     class UsernameOrEmailTokenObtainPairView(TokenObtainPairView):           serializer_class = UsernameOrEmailTokenObtainPairSerializer       
       def _parse_report_date(raw_value):
           if not raw_value:
               return None
           try:
               return datetime.strptime(raw_value, '%Y-%m-%d').date()
           except ValueError:
               return None
       
       
       
       class TokenViewSet(viewsets.ModelViewSet):
           queryset = Token.objects.all()
           serializer_class = TokenSerializer
       
           @action(detail=True, methods=['post'], permission_classes=[IsIssuer])
           def update_price(self, request, pk=None):
               token = self.get_object()
               price = request.data.get('price')
               try:
                   token.price = price
                   token.save()
                   PriceHistory.objects.create(token=token, price=price)
               except Exception as exc:
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
               return Response({'detail': 'price updated'})
       
       
       class IssuerViewSet(viewsets.ModelViewSet):
           queryset = Issuer.objects.all()
           serializer_class = IssuerSerializer
       
           @action(detail=True, methods=['post'], permission_classes=[IsIssuer])
           def sell_to_label(self, request, pk=None):
               serializer = IssuerSellSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               issuer = self.get_object()
               token = get_object_or_404(Token, pk=serializer.validated_data['token_id'])
               label = get_object_or_404(Label, pk=serializer.validated_data['label_id'])
               if not label.primary_token:
                   return Response({'detail': 'Лейбл не имеет назначенного токена'}, status=status.HTTP_400_BAD_REQUEST)
               if label.primary_token_id != token.id:
                   return Response({'detail': 'Лейбл может работать только со своим токеном'}, status=status.HTTP_400_BAD_REQUEST)
               try:
                   issuer.sell_to_label(token, label, serializer.validated_data['quantity'], serializer.validated_data['price_per_unit'])
               except Exception as exc:
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
               return Response({'detail': 'sold'})
       
       
       class LabelViewSet(viewsets.ModelViewSet):
           queryset = Label.objects.all()
           serializer_class = LabelSerializer
       
           @action(detail=True, methods=['post'], permission_classes=[IsLabel])
           def sell_to_investor(self, request, pk=None):
               serializer = LabelSellSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               label = self.get_object()
               token = label.primary_token
               if token is None:
                   return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
               investor = get_object_or_404(Investor, pk=serializer.validated_data['investor_id'])
               try:
                   label.sell_to_investor(token, investor, serializer.validated_data['quantity'], serializer.validated_data['price_per_unit'])
               except Exception as exc:
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
               return Response({'detail': 'sold'})
       
       
       class InvestorViewSet(viewsets.ModelViewSet):
           queryset = Investor.objects.all()
           serializer_class = InvestorSerializer
       
           @action(detail=True, methods=['get'], permission_classes=[IsInvestor])
           def portfolio(self, request, pk=None):
               investor = self.get_object()
               holdings = Holding.objects.filter(investor=investor)
               data = {
                   'investor': InvestorSerializer(investor).data,
                   'holdings': HoldingSerializer(holdings, many=True).data,
                   'portfolio_value': str(investor.portfolio_value()),
               }
               return Response(data)
       
       
       class HoldingViewSet(viewsets.ModelViewSet):           queryset = Holding.objects.all()           serializer_class = HoldingSerializer                     class TransactionViewSet(viewsets.ModelViewSet):           queryset = Transaction.objects.all().order_by('-created_at')           serializer_class = TransactionSerializer                     class PriceHistoryViewSet(viewsets.ModelViewSet):           queryset = PriceHistory.objects.all().order_by('-created_at')           serializer_class = PriceHistorySerializer                     class EmissionViewSet(viewsets.ModelViewSet):           queryset = Emission.objects.all().order_by('-created_at')           serializer_class = EmissionSerializer                     class DealEmitterLabelViewSet(viewsets.ModelViewSet):           queryset = DealEmitterLabel.objects.all().order_by('-created_at')           serializer_class = DealEmitterLabelSerializer                     class DealLabelInvestorViewSet(viewsets.ModelViewSet):           queryset = DealLabelInvestor.objects.all().order_by('-created_at')           serializer_class = DealLabelInvestorSerializer                     class LabelBalanceViewSet(viewsets.ModelViewSet):           queryset = LabelBalance.objects.all().order_by('-updated_at')           serializer_class = LabelBalanceSerializer                     class InvestorBalanceViewSet(viewsets.ModelViewSet):           queryset = InvestorBalance.objects.all().order_by('-updated_at')           serializer_class = InvestorBalanceSerializer                     class PayoutViewSet(viewsets.ModelViewSet):           queryset = Payout.objects.all().order_by('-created_at')           serializer_class = PayoutSerializer                     class UserProfileViewSet(viewsets.ModelViewSet):           queryset = UserProfile.objects.all()           serializer_class = UserProfileSerializer       
       
       class UserPreferenceViewSet(viewsets.ModelViewSet):
           serializer_class = UserPreferenceSerializer
       
           def get_queryset(self):
               user = self.request.user
               if user.is_authenticated:
                   return UserPreference.objects.filter(user=user).order_by('-created_at')
               return UserPreference.objects.none()
       
           def perform_create(self, serializer):
               serializer.save(user=self.request.user)
       
       
       class TokenOrderViewSet(viewsets.ModelViewSet):
           queryset = TokenOrder.objects.all().order_by('-created_at')
           serializer_class = TokenOrderSerializer
       
           def perform_create(self, serializer):
               serializer.save(created_by=self.request.user)
       
       
       class DividendScheduleViewSet(viewsets.ModelViewSet):
           queryset = DividendSchedule.objects.all().order_by('-scheduled_for')
           serializer_class = DividendScheduleSerializer
       
           def perform_create(self, serializer):
               serializer.save(created_by=self.request.user)
       
           @action(detail=True, methods=['post'], permission_classes=[IsIssuer])
           def execute(self, request, pk=None):
               schedule = self.get_object()
               try:
                   schedule.execute_schedule()
               except ValueError as exc:
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
               return Response({'detail': 'schedule executed'})
       
       
       class DividendPayoutViewSet(viewsets.ModelViewSet):
           queryset = DividendPayout.objects.all().order_by('-created_at')
           serializer_class = DividendPayoutSerializer
       
       
       class AnalyticsSnapshotViewSet(viewsets.ModelViewSet):
           queryset = AnalyticsSnapshot.objects.all().order_by('-as_of')
           serializer_class = AnalyticsSnapshotSerializer
       
       
       class AnnouncementViewSet(viewsets.ModelViewSet):
           serializer_class = AnnouncementSerializer
       
           def get_queryset(self):
               user = self.request.user
               queryset = Announcement.objects.all().order_by('-created_at')
               if user.is_authenticated:
                   profile = getattr(user, 'userprofile', None)
                   if profile and profile.role == UserProfile.ROLE_ISSUER and profile.issuer:
                       return queryset.filter(issuer=profile.issuer)
               return queryset.none()
       
           def perform_create(self, serializer):
               profile = getattr(self.request.user, 'userprofile', None)
               serializer.save(issuer=profile.issuer)
       
       
       class TokenCreationRequestViewSet(viewsets.ModelViewSet):
           serializer_class = TokenCreationRequestSerializer
       
           def get_queryset(self):
               user = self.request.user
               queryset = TokenCreationRequest.objects.all().order_by('-created_at')
               if not user.is_authenticated:
                   return queryset.none()
               profile = getattr(user, 'userprofile', None)
               if profile and profile.role == UserProfile.ROLE_ISSUER and profile.issuer:
                   return queryset.filter(issuer=profile.issuer)
               if profile and profile.role == UserProfile.ROLE_LABEL and profile.label:
                   return queryset.filter(label=profile.label)
               return queryset.none()
       
           def perform_create(self, serializer):
               profile = getattr(self.request.user, 'userprofile', None)
               issuer = profile.issuer if profile and profile.issuer else None
               if not issuer:
                   raise PermissionDenied('Доступ только для эмитента')
               serializer.save(issuer=issuer, label=profile.label if profile else None)
       
           @action(detail=True, methods=['post'])
           def approve(self, request, pk=None):
               token_request = self.get_object()
               if token_request.status not in [TokenCreationRequest.STATUS_NEW, TokenCreationRequest.STATUS_REJECTED]:
                   return Response({'detail': 'Запрос уже обработан'}, status=status.HTTP_400_BAD_REQUEST)
               with transaction.atomic():
                   token_request.status = TokenCreationRequest.STATUS_APPROVED
                   token_request.save(update_fields=['status'])
                   token = Token.objects.create(
                       issuer=token_request.issuer,
                       name=token_request.token_name,
                       symbol=token_request.symbol,
                       max_supply=token_request.quantity,
                       total_minted=Decimal('0'),
                       price=token_request.price,
                       description=token_request.description,
                   )
                   return Response({'detail': 'Запрос одобрен', 'token_id': token.id})
       
           @action(detail=True, methods=['post'])
           def reject(self, request, pk=None):
               token_request = self.get_object()
               token_request.status = TokenCreationRequest.STATUS_REJECTED
               token_request.save(update_fields=['status'])
               return Response({'detail': 'Запрос отклонён'})
       
           @action(detail=True, methods=['post'])
           def fulfill(self, request, pk=None):
               token_request = self.get_object()
               if token_request.status != TokenCreationRequest.STATUS_APPROVED:
                   return Response({'detail': 'Сначала необходимо одобрить запрос'}, status=status.HTTP_400_BAD_REQUEST)
               token_request.status = TokenCreationRequest.STATUS_FULFILLED
               token_request.save(update_fields=['status'])
               return Response({'detail': 'Отмечено как выполненный выпуск'})
       
       
       class LandingPageView(TemplateView):           template_name = 'tokens/landing.html'                  def get_context_data(self, **kwargs):               context = super().get_context_data(**kwargs)               context['contact_email'] = settings.CONTACT_EMAIL               return context       
       
       class SessionLoginView(APIView):
           permission_classes = [AllowAny]
           authentication_classes = []
       
           def post(self, request):
               username = request.data.get('username')
               password = request.data.get('password')
               user = authenticate(request, username=username, password=password)
               if not user:
                   return Response({'detail': 'Неверные учетные данные'}, status=status.HTTP_400_BAD_REQUEST)
               login(request, user)
               profile = getattr(user, 'userprofile', None)
               return Response({'detail': 'ok', 'role': getattr(profile, 'role', None)})
       
       
       @method_decorator(csrf_exempt, name='dispatch')
       class SessionLogoutView(APIView):
           permission_classes = [AllowAny]
           authentication_classes = []
       
           def post(self, request):
               logout(request)
               response = Response({'detail': 'logged_out'})
               response.delete_cookie('session_active')
               response.delete_cookie('tockens_access')
               return response
       
       
       @method_decorator(csrf_exempt, name='dispatch')
       class InvestorWithdrawView(APIView):
           permission_classes = [IsAuthenticated]
           authentication_classes = [SessionAuthentication, BasicAuthentication]
       
           def post(self, request):
               profile = getattr(request.user, 'userprofile', None)
               if not profile or profile.role != UserProfile.ROLE_INVESTOR or not profile.investor:
                   return Response({'detail': 'Доступ только для инвесторов'}, status=status.HTTP_403_FORBIDDEN)
               amount = request.data.get('amount')
               try:
                   amount = Decimal(str(amount))
               except Exception:
                   return Response({'detail': 'Некорректная сумма'}, status=status.HTTP_400_BAD_REQUEST)
               if amount <= 0:
                   return Response({'detail': 'Введите положительную сумму'}, status=status.HTTP_400_BAD_REQUEST)
               investor = profile.investor
               if investor.cash_balance < amount:
                   return Response({'detail': 'Недостаточно средств'}, status=status.HTTP_400_BAD_REQUEST)
               investor.cash_balance -= amount
               investor.save(update_fields=['cash_balance'])
               return Response({'detail': 'Заявка на вывод принята', 'remaining': str(investor.cash_balance)})
       
       
       class InvestorPortalView(LoginRequiredMixin, TemplateView):
           template_name = 'investor/dashboard.html'
           login_url = '/admin/login/'
       
           def dispatch(self, request, *args, **kwargs):
               if not request.user.is_authenticated:
                   return self.handle_no_permission()
               profile = getattr(request.user, 'userprofile', None)
               if not profile or profile.role != UserProfile.ROLE_INVESTOR or not profile.investor:
                   raise PermissionDenied('Инвесторский профиль не найден')
               return super().dispatch(request, *args, **kwargs)
       
           def get_context_data(self, **kwargs):
               context = super().get_context_data(**kwargs)
               investor = self.request.user.userprofile.investor
               labels = Label.objects.all().order_by('name')
               label_payload = []
               for label in labels:
                   label_payload.append({
                       'id': label.id,
                       'name': label.name,
                       'cash_balance': float(label.cash_balance or Decimal('0')),
                       'popularity': float(label.popularity_score or Decimal('0')),
                       'profitability': float(label.profitability_score or Decimal('0')),
                       'sales_limit': float(label.sales_limit or Decimal('0')),
                       'avatar_url': label.avatar_url or '',
                   })
               context.update({                   'investor': investor,                   'labels': labels,                   'labels_payload': label_payload,                   'contact_email': settings.CONTACT_EMAIL,               })               return context       
       
       class InvestorLabelsListView(APIView):
           permission_classes = [IsAuthenticated, IsInvestor]
       
           def get(self, request):
               payload = []
               for label in Label.objects.all().order_by('name'):
                   payload.append({
                       'id': label.id,
                       'name': label.name,
                       'cash_balance': float(label.cash_balance or Decimal('0')),
                       'popularity': float(label.popularity_score or Decimal('0')),
                       'profitability': float(label.profitability_score or Decimal('0')),
                       'sales_limit': float(label.sales_limit or Decimal('0')),
                       'avatar_url': label.avatar_url or '',
                   })
               return Response({'labels': payload})
       
       
       class IssuerPortalView(LoginRequiredMixin, TemplateView):
           template_name = 'emitter/dashboard.html'
           login_url = '/admin/login/'
       
           def dispatch(self, request, *args, **kwargs):
               if not request.user.is_authenticated:
                   return self.handle_no_permission()
               profile = getattr(request.user, 'userprofile', None)
               if not profile or profile.role != UserProfile.ROLE_ISSUER or not profile.issuer:
                   raise PermissionDenied('Доступ только для эмитентов')
               return super().dispatch(request, *args, **kwargs)
       
           def get_context_data(self, **kwargs):
               context = super().get_context_data(**kwargs)
               issuer = self.request.user.userprofile.issuer
               tokens = Token.objects.filter(issuer=issuer)
               transactions_qs = Transaction.objects.filter(token__issuer=issuer).order_by('-created_at')
               transactions = list(transactions_qs[:20])
               orders = TokenOrder.objects.filter(token__issuer=issuer, label__isnull=False).select_related('token', 'label').order_by('-created_at')[:10]
       
               total_minted = sum((t.total_minted or Decimal('0')) for t in tokens)
               available_supply = sum(
                   max((t.max_supply or Decimal('0')) - (t.total_minted or Decimal('0')), Decimal('0'))
                   for t in tokens if t.max_supply
               )
               revenue = sum((tx.quantity * tx.price_per_unit) for tx in transactions if tx.tx_type == Transaction.TYPE_ISSUE)
               active_labels = len({order.label.name for order in orders if order.label})
               last_issue = transactions_qs.filter(tx_type=Transaction.TYPE_ISSUE).first()
       
               tokens_payload = []
               for token in tokens:
                   available = None
                   if token.max_supply is not None:
                       available = max(token.max_supply - (token.total_minted or Decimal('0')), Decimal('0'))
                   tokens_payload.append({
                       'id': token.id,
                       'name': token.name,
                       'symbol': token.symbol,
                       'supply': token.total_minted,
                       'max_supply': token.max_supply,
                       'available': available,
                       'price': token.price,
                       'created': token.created_at,
                       'is_active': token.is_active,
                       'status': 'Активен' if token.is_active else 'Приостановлен',
                       'description': token.description,
                   })
               if not tokens_payload:
                   tokens_payload = [
                       {'id': 0, 'name': 'AUR Token', 'symbol': 'AUR', 'supply': 500000, 'max_supply': 1000000, 'available': 500000,
                        'price': Decimal('12.5'), 'is_active': True, 'status': 'Активен', 'description': 'Музыкальная сеть Aurora'},
                   ]
       
               orders_payload = [
                   {
                       'id': order.id,
                       'token': order.token.symbol if order.token else '',
                       'label': order.label.name if order.label else '',
                       'quantity': order.quantity,
                       'price': order.price_per_unit,
                       'status': order.status,
                       'created_at': order.created_at,
                   } for order in orders
               ]
       
               history = list(transactions_qs.filter(tx_type=Transaction.TYPE_ISSUE))
               analytics_points = []
               emissions_table = []
               if history:
                   for tx in history[::-1]:
                       analytics_points.append({'label': tx.created_at.strftime('%d.%m'), 'value': float(tx.quantity * tx.price_per_unit)})
                       emissions_table.append({
                           'date': tx.created_at,
                           'token': tx.token.symbol,
                           'quantity': tx.quantity,
                           'comment': f"Продажа лейблу {tx.to_name}" if tx.to_name else 'Выпуск токена',
                       })
                   analytics_points = analytics_points[:12]
               else:
                   start = timezone.now() - timezone.timedelta(days=60)
                   for i in range(12):
                       analytics_points.append({
                           'label': (start + timezone.timedelta(days=i * 5)).strftime('%d.%m'),
                           'value': round(20000 + i * 1500, 2),
                       })
                   emissions_table = [
                       {
                           'date': timezone.now(),
                           'token': 'AUR',
                           'quantity': 20000,
                           'comment': 'Продажа лейблу Nebula Music',
                       }
                   ]
       
               labels_summary = []
               for label in Label.objects.all():
                   tokens_bought = Holding.objects.filter(label=label).aggregate(total=models.Sum('quantity'))['total'] or Decimal('0')
                   labels_summary.append({
                       'id': label.id,
                       'name': label.name,
                       'contact': getattr(label, 'contact_email', 'not-set'),
                       'quantity': tokens_bought,
                       'volume': label.cash_balance,
                       'rating': label.popularity_score or Decimal('0'),
                       'limit': label.sales_limit,
                   })
               if not labels_summary:
                   labels_summary = [
                       {'name': 'Nebula Music', 'contact': 'nebula@example.com', 'quantity': 45000, 'volume': 520000, 'rating': Decimal('9.2')},
                       {'name': 'Aurora Label', 'contact': 'aurora@example.com', 'quantity': 22000, 'volume': 230000, 'rating': Decimal('8.5')},
                   ]
       
               announcements = Announcement.objects.filter(issuer=issuer).order_by('-created_at')[:5]
               news_payload = [
                   {'title': a.title, 'text': a.message, 'timestamp': a.created_at}
                   for a in announcements
               ] or [
                   {'title': 'Новая эмиссия AUR', 'text': 'Запущена расширенная партия токена AUR.', 'timestamp': timezone.now()},
               ]
       
               token_requests = TokenCreationRequest.objects.filter(issuer=issuer).order_by('-created_at')
       
               context.update({                   'issuer': issuer,                   'summary': {                       'total_minted': total_minted,                       'available_supply': available_supply,                       'price': tokens.first().price if tokens else Decimal('0'),                       'revenue': revenue,                       'active_labels': active_labels,                       'last_issue': last_issue.created_at if last_issue else None,                       'last_update': timezone.now(),                   },                   'tokens': tokens_payload,                   'orders': orders_payload,                   'analytics_labels': json.dumps([p['label'] for p in analytics_points]),                   'analytics_values': json.dumps([p['value'] for p in analytics_points]),                   'news_feed': news_payload,                   'labels_summary': labels_summary,                   'labels': Label.objects.all().order_by('name'),                   'investors': Investor.objects.all().order_by('name'),                   'issuer_id': issuer.id,                   'issuer_id_js': json.dumps(issuer.id if issuer else None),                   'emissions': emissions_table,                   'token_requests': token_requests,                   'contact_email': settings.CONTACT_EMAIL,               })               return context
       
       
       class LabelPortalView(LoginRequiredMixin, TemplateView):
           template_name = 'label/dashboard.html'
           login_url = '/admin/login/'
       
           def dispatch(self, request, *args, **kwargs):
               if not request.user.is_authenticated:
                   return self.handle_no_permission()
               profile = getattr(request.user, 'userprofile', None)
               if not profile or profile.role != UserProfile.ROLE_LABEL or not profile.label:
                   raise PermissionDenied('Недостаточно прав для доступа к панели лейбла')
               return super().dispatch(request, *args, **kwargs)
       
           def get_context_data(self, **kwargs):
               context = super().get_context_data(**kwargs)
               label = self.request.user.userprofile.label
               token = label.primary_token
               balances = LabelBalance.objects.filter(label=label)
               if token:
                   balances = balances.filter(token=token)
               total_tokens = balances.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
               emitter_deals = DealEmitterLabel.objects.filter(label=label)
               if token:
                   emitter_deals = emitter_deals.filter(token=token)
               total_cost = emitter_deals.aggregate(
                   total=models.Sum(models.F('amount') * models.F('price_per_token'))
               )['total'] or Decimal('0')
               avg_price = total_cost / total_tokens if total_tokens else Decimal('0')
       
               investor_sales = DealLabelInvestor.objects.filter(label=label)
               if token:
                   investor_sales = investor_sales.filter(token=token)
               total_revenue = investor_sales.aggregate(
                   total=models.Sum(models.F('amount') * models.F('price_per_token'))
               )['total'] or Decimal('0')
               label_index = avg_price
               investor_deals = investor_sales
               if investor_deals.exists():
                   qty = investor_deals.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
                   val = investor_deals.aggregate(
                       total=models.Sum(models.F('amount') * models.F('price_per_token'))
                   )['total'] or Decimal('0')
                   if qty > 0:
                       label_index = val / qty
       
               token_filter = {'token': token} if token else {}
               context.update({
                   'label': label,
                   'label_token': token,
                   'last_update': timezone.now(),
                   'stats': {
                       'total_tokens': total_tokens,
                       'avg_price': avg_price,
                       'available': total_tokens,
                       'active_deals': investor_sales.count(),
                       'total_spent': total_cost,
                       'pnl': total_revenue - total_cost,
                       'label_index': label_index,
                   },
                   'investors': Investor.objects.all().order_by('name'),
                   'initial_label_requests': LabelOrderSerializer(
                       TokenOrder.objects.filter(
                           label=label,
                           order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                           status__in=[
                               TokenOrder.STATUS_NEW,
                               TokenOrder.STATUS_WAIT_PAYMENT,
                               TokenOrder.STATUS_APPROVED,
                           ],
                           **token_filter,
                       ).select_related('token', 'issuer').order_by('-created_at'),
                       many=True,
                   ).data,
                   'initial_investor_requests': LabelInvestorOrderSerializer(
                       TokenOrder.objects.filter(
                           label=label,
                           order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                           status__in=[
                               TokenOrder.STATUS_NEW,
                               TokenOrder.STATUS_WAIT_PAYMENT,
                               TokenOrder.STATUS_APPROVED,
                           ],
                           **token_filter,
                       ).select_related('token', 'investor').order_by('-created_at'),
                       many=True,
                   ).data,
                   'initial_demand': self._build_demand_snapshot(label, token),
                   'pending_label_requests': TokenOrder.objects.filter(
                       label=label,
                       order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                       status=TokenOrder.STATUS_NEW,
                       **token_filter,
                   ).count(),
                   'awaiting_label_payments': TokenOrder.objects.filter(
                       label=label,
                       order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                       status__in=[TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED],
                       **token_filter,
                   ).count(),
                   'pending_investor_requests': TokenOrder.objects.filter(
                       label=label,
                       order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                       status=TokenOrder.STATUS_NEW,
                       **token_filter,
                   ).count(),
                   'awaiting_investor_payments': TokenOrder.objects.filter(                       label=label,                       order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,                       status__in=[TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT],                       **token_filter,                   ).count(),                   'contact_email': settings.CONTACT_EMAIL,               })               return context
       
           @staticmethod
           def _build_demand_snapshot(label, token):
               if not token:
                   return {
                       'tokens': [],
                       'pending_requests': 0,
                       'generated_at': timezone.now().isoformat(),
                   }
               demand_qs = (
                   TokenOrder.objects.filter(
                       label=label,
                       token=token,
                       order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                       status__in=[
                           TokenOrder.STATUS_NEW,
                           TokenOrder.STATUS_APPROVED,
                           TokenOrder.STATUS_WAIT_PAYMENT,
                       ],
                   )
                   .values('token_id')
                   .annotate(total_qty=models.Sum('quantity'))
               )
               token_ids = [entry['token_id'] for entry in demand_qs if entry['token_id']]
               tokens = {token.id: token for token in Token.objects.filter(id__in=token_ids)}
               balances = {
                   balance.token_id: balance.amount
                   for balance in LabelBalance.objects.filter(label=label, token_id__in=token_ids)
               }
               items = []
               for entry in demand_qs:
                   token_id = entry['token_id']
                   total_qty = entry['total_qty'] or Decimal('0')
                   token = tokens.get(token_id)
                   available = balances.get(token_id, Decimal('0'))
                   recommended = max(total_qty - available, Decimal('0'))
                   items.append({
                       'token_id': token_id,
                       'token_symbol': token.symbol if token else '',
                       'token_name': token.name if token else '',
                       'pending_quantity': float(total_qty),
                       'available_quantity': float(available),
                       'recommended_quantity': float(recommended),
                   })
               pending_requests = TokenOrder.objects.filter(
                   label=label,
                   token=token,
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                   status=TokenOrder.STATUS_NEW,
               ).count()
               return {
                   'tokens': items,
                   'pending_requests': pending_requests,
                   'generated_at': timezone.now().isoformat(),
               }
       
       
       class LabelStatsView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               token = label.primary_token
               balances = LabelBalance.objects.filter(label=label)
               if token:
                   balances = balances.filter(token=token)
               total_tokens = balances.aggregate(total=models.Sum('amount'))['total'] or Decimal('0')
               emitter_deals = DealEmitterLabel.objects.filter(label=label)
               if token:
                   emitter_deals = emitter_deals.filter(token=token)
               total_spent = emitter_deals.aggregate(
                   total=models.Sum(models.F('amount') * models.F('price_per_token'))
               )['total'] or Decimal('0')
               investor_sales = DealLabelInvestor.objects.filter(label=label)
               if token:
                   investor_sales = investor_sales.filter(token=token)
               total_revenue = investor_sales.aggregate(
                   total=models.Sum(models.F('amount') * models.F('price_per_token'))
               )['total'] or Decimal('0')
               avg_price = total_spent / total_tokens if total_tokens else Decimal('0')
               token_filter = {'token': token} if token else {}
               pending_investor_requests = TokenOrder.objects.filter(
                   label=label,
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                   status=TokenOrder.STATUS_NEW,
                   **token_filter,
               ).count()
               awaiting_investor_payments = TokenOrder.objects.filter(
                   label=label,
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                   status__in=[TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT],
                   **token_filter,
               ).count()
               pending_label_requests = TokenOrder.objects.filter(
                   label=label,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                   status=TokenOrder.STATUS_NEW,
                   **token_filter,
               ).count()
               awaiting_label_payments = TokenOrder.objects.filter(
                   label=label,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                   status__in=[TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED],
                   **token_filter,
               ).count()
               data = {
                   'total_tokens': float(total_tokens),
                   'avg_price': float(avg_price),
                   'available': float(total_tokens),
                   'active_deals': awaiting_investor_payments,
                   'total_spent': float(total_spent),
                   'pnl': float(total_revenue - total_spent),
                   'label_index': float(avg_price),
                   'pending_investor_requests': pending_investor_requests,
                   'awaiting_investor_payments': awaiting_investor_payments,
                   'pending_label_requests': pending_label_requests,
                   'awaiting_label_payments': awaiting_label_payments,
               }
               return Response(data)
       
       
       class LabelTokensView(APIView):           permission_classes = [IsAuthenticated, IsLabel]                  def get(self, request):               label = request.user.userprofile.label               token = label.primary_token               data = LabelTokenSerializer(token, context={'label': label}).data if token else None               return Response({'tokens': [data] if data else [], 'token': data})       
       
       class LabelBuyView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request):
               serializer = LabelPurchaseSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               label = request.user.userprofile.label
               token = label.primary_token
               if token is None:
                   return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
               quantity = serializer.validated_data['quantity']
               price = serializer.validated_data['price']
       
               issuer = token.issuer
               try:
                   issuer.sell_to_label(token, label, quantity, price)
                   TokenOrder.objects.create(
                       token=token,
                       issuer=issuer,
                       label=label,
                       order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                       status=TokenOrder.STATUS_FILLED,
                       quantity=quantity,
                       price_per_unit=price,
                       notes=serializer.validated_data.get('comment', ''),
                       created_by=request.user,
                       processed_at=timezone.now(),
                   )
               except Exception as exc:
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
               return Response({'detail': 'purchase completed'})
       
       
       class LabelWalletDepositView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request):
               label = request.user.userprofile.label
               amount = request.data.get('amount')
               try:
                   amount = Decimal(str(amount))
               except Exception:
                   return Response({'detail': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)
               if amount <= 0:
                   return Response({'detail': 'Amount must be positive'}, status=status.HTTP_400_BAD_REQUEST)
               label.cash_balance += amount
               label.save(update_fields=['cash_balance'])
               return Response({'detail': 'deposit completed', 'balance': str(label.cash_balance)})
       
       
       class LabelBalanceView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               token = label.primary_token
               balances = LabelBalance.objects.filter(label=label)
               if token:
                   balances = balances.filter(token=token)
               balances = balances.select_related('token')
               serializer = LabelBalanceSerializer(balances, many=True)
               return Response({'balances': serializer.data, 'token': token.id if token else None})
       
       
       class LabelDealCreateView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request):
               serializer = LabelSaleSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               label = request.user.userprofile.label
               token = label.primary_token
               if token is None:
                   return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
               investor = get_object_or_404(Investor, pk=serializer.validated_data['investor_id'])
               amount = serializer.validated_data['amount']
               price = serializer.validated_data['price_per_token']
               total = amount * price
               if investor.cash_balance < total:
                   return Response({'detail': 'Investor has insufficient funds'}, status=status.HTTP_400_BAD_REQUEST)
       
               with transaction.atomic():
                   balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                       label=label,
                       token=token,
                       defaults={'amount': Decimal('0')}
                   )
                   if balance.amount < amount:
                       return Response({'detail': 'Недостаточно токенов на балансе'}, status=status.HTTP_400_BAD_REQUEST)
       
                   inv_balance, _ = InvestorBalance.objects.select_for_update().get_or_create(
                       investor=investor,
                       token=token,
                       defaults={'amount': Decimal('0'), 'invested_sum': Decimal('0')}
                   )
       
                   balance.amount -= amount
                   balance.save()
       
                   inv_balance.amount += amount
                   inv_balance.invested_sum += total
                   inv_balance.save()
       
                   label.cash_balance += total
                   label.save()
                   investor.cash_balance -= total
                   investor.save()
       
                   deal = DealLabelInvestor.objects.create(
                       token=token,
                       label=label,
                       investor=investor,
                       amount=amount,
                       price_per_token=price,
                   )
               return Response(DealLabelInvestorSerializer(deal).data, status=status.HTTP_201_CREATED)
       
       
       class LabelRequestCreateView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request):
               serializer = LabelPurchaseSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               label = request.user.userprofile.label
               token = label.primary_token
               if token is None:
                   return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
               order = TokenOrder.objects.create(
                   token=token,
                   issuer=token.issuer,
                   label=label,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                   status=TokenOrder.STATUS_NEW,
                   quantity=serializer.validated_data['quantity'],
                   price_per_unit=serializer.validated_data['price'],
                   notes=serializer.validated_data.get('comment', ''),
                   created_by=request.user,
               )
               return Response(LabelOrderSerializer(order).data, status=status.HTTP_201_CREATED)
       
       
       class LabelRequestListView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               statuses = [
                   TokenOrder.STATUS_NEW,
                   TokenOrder.STATUS_WAIT_PAYMENT,
                   TokenOrder.STATUS_APPROVED,
               ]
               orders = TokenOrder.objects.filter(
                   label=label,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                   status__in=statuses,
               ).select_related('token', 'issuer')
               serializer = LabelOrderSerializer(orders, many=True)
               return Response({
                   'requests': serializer.data,
                   'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
                   'awaiting_payment': orders.filter(
                       status__in=[TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED]
                   ).count(),
               })
       
       
       class LabelDemandRecommendationView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               token = label.primary_token
               snapshot = LabelPortalView._build_demand_snapshot(label, token)
               if token:
                   pending_requests = TokenOrder.objects.filter(
                       label=label,
                       token=token,
                       order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                       status=TokenOrder.STATUS_NEW,
                   ).count()
               else:
                   pending_requests = 0
               snapshot['pending_requests'] = pending_requests
               return Response(snapshot)
       
       
       class LabelRequestActionView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request, pk, action):
               label = request.user.userprofile.label
               order = get_object_or_404(
                   TokenOrder.objects.select_related('token', 'issuer'),
                   pk=pk,
                   label=label,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
               )
               if action == 'cancel':
                   if order.status not in (TokenOrder.STATUS_NEW, TokenOrder.STATUS_APPROVED):
                       return Response({'detail': 'Нельзя отменить завершённый запрос'}, status=status.HTTP_400_BAD_REQUEST)
                   order.status = TokenOrder.STATUS_REJECTED
                   order.processed_at = timezone.now()
                   order.save(update_fields=['status', 'processed_at'])
                   return Response({'detail': 'request cancelled'})
       
               if action != 'pay':
                   return Response({'detail': 'Unsupported action'}, status=status.HTTP_400_BAD_REQUEST)
       
               if order.status not in (TokenOrder.STATUS_WAIT_PAYMENT, TokenOrder.STATUS_APPROVED):
                   return Response({'detail': 'Запрос пока не подтверждён эмитентом'}, status=status.HTTP_400_BAD_REQUEST)
       
               if not label.primary_token:
                   return Response({'detail': 'Лейблу не назначен токен'}, status=status.HTTP_400_BAD_REQUEST)
               if order.token_id and order.token_id != label.primary_token_id:
                   return Response({'detail': 'Заявка относится к другому токену'}, status=status.HTTP_400_BAD_REQUEST)
       
               payment_method = request.data.get('payment_method')
               valid_methods = {choice[0] for choice in TokenOrder.PAYMENT_METHOD_CHOICES}
               if payment_method not in valid_methods:
                   return Response({'detail': 'Укажите способ оплаты'}, status=status.HTTP_400_BAD_REQUEST)
               payment_reference = request.data.get('payment_reference', '')
       
               token = order.token
               issuer = order.issuer
               amount = order.quantity or Decimal('0')
               price = order.price_per_unit or Decimal('0')
               total = amount * price
       
               try:
                   with transaction.atomic():
                       token_locked = Token.objects.select_for_update().get(pk=token.pk)
                       label_locked = Label.objects.select_for_update().get(pk=label.pk)
                       issuer_locked = None
                       if issuer:
                           issuer_locked = Issuer.objects.select_for_update().get(pk=issuer.pk)
                       balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                           label=label_locked,
                           token=token_locked,
                           defaults={'amount': Decimal('0')},
                       )
                       if token_locked.max_supply and token_locked.total_minted + amount > token_locked.max_supply:
                           raise ValueError('Превышен лимит эмиссии токена')
                       if label_locked.cash_balance < total:
                           raise ValueError('Недостаточно средств на счёте лейбла')
       
                       token_locked.total_minted += amount
                       token_locked.price = price
                       token_locked.save(update_fields=['total_minted', 'price'])
       
                       label_locked.cash_balance -= total
                       label_locked.save(update_fields=['cash_balance'])
       
                       if issuer_locked:
                           issuer_locked.cash_balance += total
                           issuer_locked.save(update_fields=['cash_balance'])
       
                       balance.amount += amount
                       balance.save(update_fields=['amount', 'updated_at'])
       
                       deal = DealEmitterLabel.objects.create(
                           token=token_locked,
                           emitter=issuer_locked or issuer,
                           label=label_locked,
                           amount=amount,
                           price_per_token=price,
                       )
       
                       order.status = TokenOrder.STATUS_FILLED
                       order.processed_at = timezone.now()
                       order.reserved_amount = Decimal('0')
                       order.payment_method = payment_method
                       order.payment_reference = payment_reference
                       order.paid_at = timezone.now()
                       order.save(update_fields=['status', 'processed_at', 'reserved_amount', 'payment_method', 'payment_reference', 'paid_at'])
               except ValueError as exc:
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
       
               return Response({'detail': 'payment completed', 'deal_id': deal.id})
       
       
       
       
       class LabelDealsView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               deals = DealLabelInvestor.objects.filter(label=label).select_related('token', 'investor').order_by('-created_at')
               serializer = DealLabelInvestorSerializer(deals, many=True)
               return Response({'deals': serializer.data})
       
       
       class LabelDealsExportView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               deals = DealLabelInvestor.objects.filter(label=label).select_related('token', 'investor')
               buffer = io.StringIO()
               writer = csv.writer(buffer)
               writer.writerow(['id', 'token', 'investor', 'quantity', 'price', 'created_at'])
               for deal in deals:
                   writer.writerow([
                       deal.id,
                       deal.token.symbol if deal.token else '',
                       deal.investor.name if deal.investor else '',
                       deal.amount,
                       deal.price_per_token,
                       deal.created_at.isoformat(),
                   ])
               response = HttpResponse(buffer.getvalue(), content_type='text/csv')
               response['Content-Disposition'] = 'attachment; filename="label_deals.csv"'
               return response
       
       class LabelDealsImportView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request):
               profile = getattr(request.user, 'userprofile', None)
               label = getattr(profile, 'label', None)
               if not label:
                   return Response({'detail': 'label profile required'}, status=status.HTTP_400_BAD_REQUEST)
       
               upload = request.FILES.get('file')
               if not upload:
                   return Response({'detail': 'CSV file is required as "file"'}, status=status.HTTP_400_BAD_REQUEST)
       
               try:
                   content = upload.read().decode('utf-8-sig')
               except UnicodeDecodeError:
                   return Response({'detail': 'invalid CSV encoding, expected UTF-8'}, status=status.HTTP_400_BAD_REQUEST)
       
               reader = csv.DictReader(io.StringIO(content))
               required = {'token_id', 'investor_id', 'amount', 'price_per_token'}
               if not reader.fieldnames or not required.issubset({name.strip() for name in reader.fieldnames}):
                   return Response(
                       {'detail': 'required headers: token_id, investor_id, amount, price_per_token'},
                       status=status.HTTP_400_BAD_REQUEST,
                   )
       
               imported = 0
               errors = []
               for idx, row in enumerate(reader, start=2):
                   try:
                       token = Token.objects.get(pk=int(row.get('token_id')))
                       investor = Investor.objects.get(pk=int(row.get('investor_id')))
                       amount = Decimal(str(row.get('amount')))
                       price = Decimal(str(row.get('price_per_token')))
                       if amount <= 0 or price <= 0:
                           raise ValueError('amount and price_per_token must be > 0')
                       label.sell_to_investor(token, investor, amount, price)
                       imported += 1
                   except Exception as exc:
                       errors.append({'line': idx, 'error': str(exc)})
       
               response_status = status.HTTP_200_OK if imported > 0 else status.HTTP_400_BAD_REQUEST
               return Response({'imported': imported, 'errors': errors}, status=response_status)
       
       class LabelProfitView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               cost_qs = DealEmitterLabel.objects.filter(label=label).values('token__symbol').annotate(
                   total_amount=models.Sum('amount'),
                   total_cost=models.Sum(models.F('amount') * models.F('price_per_token')),
               )
               revenue_qs = DealLabelInvestor.objects.filter(label=label).values('token__symbol').annotate(
                   total_amount=models.Sum('amount'),
                   total_revenue=models.Sum(models.F('amount') * models.F('price_per_token')),
               )
               profit_map = {entry['token__symbol']: entry for entry in cost_qs}
               for entry in revenue_qs:
                   symbol = entry['token__symbol']
                   item = profit_map.setdefault(symbol, {'token__symbol': symbol, 'total_amount': Decimal('0'), 'total_cost': Decimal('0')})
                   item['total_revenue'] = entry['total_revenue'] or Decimal('0')
       
               payload = []
               for symbol, data in profit_map.items():
                   cost = data.get('total_cost') or Decimal('0')
                   revenue = data.get('total_revenue') or Decimal('0')
                   payload.append({
                       'token': symbol,
                       'cost': float(cost),
                       'revenue': float(revenue),
                       'profit': float(revenue - cost),
                   })
               return Response({'profit': payload})
       
       
       class LabelInvestorRequestListView(APIView):           permission_classes = [IsAuthenticated, IsLabel]                  def get(self, request):               label = request.user.userprofile.label               orders = TokenOrder.objects.filter(
                   label=label,
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                   status__in=[
                       TokenOrder.STATUS_NEW,
                       TokenOrder.STATUS_APPROVED,
                       TokenOrder.STATUS_WAIT_PAYMENT,
                   ],
               ).select_related('token', 'investor').order_by('-created_at')               balances = (                   LabelBalance.objects.filter(label=label, amount__gt=Decimal('0'))                   .values('token_id')                   .annotate(total=models.Sum('amount'))               )               balance_map = {entry['token_id']: entry['total'] or Decimal('0') for entry in balances}               serializer = LabelInvestorOrderSerializer(orders, many=True, context={'balance_map': balance_map})               return Response({
                   'requests': serializer.data,
                   'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
                   'awaiting_payment': orders.filter(
                       status__in=[TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT]
                   ).count(),
               })
       
       
       class LabelInvestorRequestActionView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request, pk, action):
               label = request.user.userprofile.label
               order = get_object_or_404(
       
                   TokenOrder.objects.select_related('token', 'investor'),
       
                   pk=pk,
       
                   label=label,
       
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
       
               )
       
               if action not in ['approve', 'reject']:
       
                   return Response({'detail': 'Unsupported action'}, status=status.HTTP_400_BAD_REQUEST)
       
       
       
               if action == 'reject':
       
                   with transaction.atomic():
                       if order.status in (TokenOrder.STATUS_APPROVED, TokenOrder.STATUS_WAIT_PAYMENT) and order.reserved_amount:
                           balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                               label=label,
                               token=order.token,
                               defaults={'amount': Decimal('0')},
                           )
                           balance.amount += order.reserved_amount
                           balance.save(update_fields=['amount', 'updated_at'])
                           order.reserved_amount = Decimal('0')
       
                       order.status = TokenOrder.STATUS_REJECTED
       
                       order.processed_at = timezone.now()
       
                       order.save(update_fields=['status', 'processed_at', 'reserved_amount'])
       
                   return Response({'detail': 'request rejected'})
       
       
       
               if order.status != TokenOrder.STATUS_NEW:
                   return Response({'detail': '?????? ??? ?????????'}, status=status.HTTP_400_BAD_REQUEST)
       
               try:
                   with transaction.atomic():
                       balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                           label=label,
                           token=order.token,
                           defaults={'amount': Decimal('0')},
                       )
       
                       if balance.amount < order.quantity:
                           raise ValueError('???????????? ??????? ?? ??????? ??? ????????????? ??????')
       
                       balance.amount -= order.quantity
                       balance.save(update_fields=['amount', 'updated_at'])
                       order.status = TokenOrder.STATUS_APPROVED
                       order.processed_at = timezone.now()
                       order.reserved_amount = order.quantity
                       order.save(update_fields=['status', 'processed_at', 'reserved_amount'])
       
               except ValueError as exc:
       
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
       
               return Response({'detail': 'request approved'})
       
       
       class LabelIndexDataView(APIView):           permission_classes = [IsAuthenticated, IsLabel]                  def get(self, request):               label = request.user.userprofile.label               date_from = _parse_report_date(request.query_params.get('date_from'))               date_to = _parse_report_date(request.query_params.get('date_to'))                      deals = DealLabelInvestor.objects.filter(label=label)               if date_from:                   deals = deals.filter(created_at__date__gte=date_from)               if date_to:                   deals = deals.filter(created_at__date__lte=date_to)               deals = deals.order_by('created_at')                      history = []               total_qty = Decimal('0')               total_cost = Decimal('0')               for deal in deals:                   qty = deal.amount or Decimal('0')                   total_qty += qty                   total_cost += qty * (deal.price_per_token or Decimal('0'))                   price = total_cost / total_qty if total_qty else Decimal('0')                   history.append({                       'timestamp': deal.created_at.isoformat(),                       'price': float(price),                   })                      if request.query_params.get('export') == 'csv':                   buffer = io.StringIO()                   writer = csv.writer(buffer)                   writer.writerow(['timestamp', 'index_price'])                   for point in history:                       writer.writerow([point['timestamp'], point['price']])                   response = HttpResponse(buffer.getvalue(), content_type='text/csv')                   response['Content-Disposition'] = 'attachment; filename="label_index.csv"'                   return response                      return Response({'history': history})                     class LabelHistoryView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               entries = []
               label_deals = DealLabelInvestor.objects.filter(label=label).order_by('-created_at')[:10]
               for deal in label_deals:
                   entries.append({
                       'timestamp': deal.created_at,
                       'event_type': 'sell',
                       'description': f"{deal.token.symbol} → {deal.investor.name}",
                       'amount': deal.amount * deal.price_per_token,
                   })
               emitter_deals = DealEmitterLabel.objects.filter(label=label).order_by('-created_at')[:10]
               for deal in emitter_deals:
                   entries.append({
                       'timestamp': deal.created_at,
                       'event_type': 'buy',
                       'description': f"{deal.token.symbol} от {deal.emitter.name}",
                       'amount': deal.amount * deal.price_per_token,
                   })
               entries = sorted(entries, key=lambda x: x['timestamp'], reverse=True)[:20]
               serializer = LabelHistorySerializer(entries, many=True)
               return Response({'history': serializer.data})
       
       
       class LabelNewsView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               label = request.user.userprofile.label
               issuer_ids = LabelBalance.objects.filter(label=label).values_list('token__issuer_id', flat=True)
               announcements = Announcement.objects.filter(
                   models.Q(audience=Announcement.AUDIENCE_ALL) |
                   models.Q(audience=Announcement.AUDIENCE_LABEL)
               )
               if issuer_ids:
                   announcements = announcements.filter(issuer_id__in=issuer_ids)
               announcements = announcements.order_by('-created_at')[:10]
               serializer = AnnouncementSerializer(announcements, many=True)
               return Response({'news': serializer.data})
       
       
       class LabelProfileUpdateView(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def post(self, request):
               label = request.user.userprofile.label
               serializer = LabelProfileSerializer(label, data=request.data, partial=True)
               serializer.is_valid(raise_exception=True)
               serializer.save()
               return Response({'detail': 'profile updated', 'label': serializer.data})
       
       
       class InvestorRequestCreateView(APIView):
           permission_classes = [IsAuthenticated, IsInvestor]
       
           def post(self, request):
               serializer = InvestorPurchaseSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               profile = request.user.userprofile
               investor = profile.investor
               label = get_object_or_404(Label, pk=serializer.validated_data['label_id'])
               token = label.primary_token
               if token is None:
                   return Response({'detail': 'У выбранного лейбла нет назначенного токена'}, status=status.HTTP_400_BAD_REQUEST)
               order = TokenOrder.objects.create(
                   token=token,
                   issuer=token.issuer,
                   label=label,
                   investor=investor,
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
                   status=TokenOrder.STATUS_NEW,
                   quantity=serializer.validated_data['quantity'],
                   price_per_unit=serializer.validated_data['price'],
                   investment_amount=serializer.validated_data.get('investment_amount'),
                   investment_term_days=serializer.validated_data.get('investment_term_days'),
                   notes=serializer.validated_data.get('comment', ''),
                   created_by=request.user,
               )
               return Response({'detail': 'request created', 'order_id': order.id}, status=status.HTTP_201_CREATED)
       
       
       class LabelProfitAPIView(LabelProfitView):
           """Deprecated alias for backward compatibility."""
           pass
       
       
       class InvestorRequestListView(APIView):
           permission_classes = [IsAuthenticated, IsInvestor]
       
           def get(self, request):
               investor = request.user.userprofile.investor
               orders = TokenOrder.objects.filter(
                   investor=investor,
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
               ).select_related('token', 'label').order_by('-created_at')
               serializer = InvestorOrderSerializer(orders, many=True)
               return Response({
                   'requests': serializer.data,
                   'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
                   'awaiting_payment': orders.filter(status=TokenOrder.STATUS_APPROVED).count(),
               })
       
       
       class InvestorRequestExecuteView(APIView):
           permission_classes = [IsAuthenticated, IsInvestor]
       
           def post(self, request, pk):
               investor_profile = request.user.userprofile
               investor = investor_profile.investor
               order = get_object_or_404(
                   TokenOrder.objects.select_related('token', 'label', 'investor'),
                   pk=pk,
                   investor=investor,
                   order_type=TokenOrder.TYPE_INVESTOR_PURCHASE,
               )
               if order.status != TokenOrder.STATUS_APPROVED:
                   return Response({'detail': 'Заявка ещё не подтверждена лейблом'}, status=status.HTTP_400_BAD_REQUEST)
               if not order.label:
                   return Response({'detail': 'Не указан лейбл для сделки'}, status=status.HTTP_400_BAD_REQUEST)
               total = (order.quantity or Decimal('0')) * (order.price_per_unit or Decimal('0'))
               try:
                   with transaction.atomic():
                       investor_locked = Investor.objects.select_for_update().get(pk=investor.pk)
                       label_locked = Label.objects.select_for_update().get(pk=order.label.pk)
                       if investor_locked.cash_balance < total:
                           raise ValueError('Недостаточно средств у инвестора')
                       inv_balance, _ = InvestorBalance.objects.select_for_update().get_or_create(
                           investor=investor_locked,
                           token=order.token,
                           defaults={'amount': Decimal('0'), 'invested_sum': Decimal('0')},
                       )
                       investor_locked.cash_balance -= total
                       investor_locked.save(update_fields=['cash_balance'])
                       label_locked.cash_balance += total
                       label_locked.save(update_fields=['cash_balance'])
                       inv_balance.amount += order.quantity
                       inv_balance.invested_sum += total
                       inv_balance.save(update_fields=['amount', 'invested_sum', 'updated_at'])
       
                       deal = DealLabelInvestor.objects.create(
                           token=order.token,
                           label=label_locked,
                           investor=investor_locked,
                           amount=order.quantity,
                           price_per_token=order.price_per_unit,
                       )
       
                       order.status = TokenOrder.STATUS_FILLED
                       order.processed_at = timezone.now()
                       order.reserved_amount = Decimal('0')
                       order.save(update_fields=['status', 'processed_at', 'reserved_amount'])
               except ValueError as exc:
                   return Response({'detail': str(exc)}, status=status.HTTP_400_BAD_REQUEST)
               return Response({'detail': 'purchase completed', 'deal_id': deal.id})
       
       
       class InvestorLabelTokensView(APIView):           permission_classes = [IsAuthenticated, IsInvestor]                  def get(self, request, label_id):               label = get_object_or_404(Label, pk=label_id)               token = label.primary_token               if not token:                   return Response({'tokens': []})               display_name = label.token_display_name or token.name               return Response({'tokens': [{                   'id': token.id,                   'name': display_name,                   'symbol': token.symbol,               }]})       
       
       class InvestorPortfolioView(APIView):
           permission_classes = [IsAuthenticated, IsInvestor]
       
           def get(self, request):
               investor = request.user.userprofile.investor
               balances = InvestorBalance.objects.filter(investor=investor).select_related('token')
               serializer = InvestorBalanceSerializer(balances, many=True)
               return Response({
                   'cash_balance': float(investor.cash_balance),
                   'balances': serializer.data,
               })
       
       
       class InvestorPayoutsView(APIView):
           permission_classes = [IsAuthenticated, IsInvestor]
       
           def get(self, request):
               investor = request.user.userprofile.investor
               payouts = Payout.objects.filter(investor=investor).select_related('token').order_by('-created_at')
               serializer = PayoutSerializer(payouts, many=True)
               return Response({'payouts': serializer.data})
       
       
       class InvestorROIView(APIView):           permission_classes = [IsAuthenticated, IsInvestor]                  def get(self, request):               investor = request.user.userprofile.investor               date_from = _parse_report_date(request.query_params.get('date_from'))               date_to = _parse_report_date(request.query_params.get('date_to'))                      payload = []               balances = InvestorBalance.objects.filter(investor=investor).select_related('token')               for balance in balances:                   invested = balance.invested_sum or Decimal('0')                   payouts_qs = Payout.objects.filter(investor=investor, token=balance.token)                   if date_from:                       payouts_qs = payouts_qs.filter(created_at__date__gte=date_from)                   if date_to:                       payouts_qs = payouts_qs.filter(created_at__date__lte=date_to)                          payouts_sum = payouts_qs.aggregate(total=models.Sum('payout_sum'))['total'] or Decimal('0')                   roi = float((payouts_sum / invested) * 100) if invested > 0 else 0.0                   payload.append({                       'token': balance.token.symbol,                       'invested_sum': float(invested),                       'payout_total': float(payouts_sum),                       'roi_percent': roi,                   })                      if request.query_params.get('export') == 'csv':                   buffer = io.StringIO()                   writer = csv.writer(buffer)                   writer.writerow(['token', 'invested_sum', 'payout_total', 'roi_percent'])                   for row in payload:                       writer.writerow([row['token'], row['invested_sum'], row['payout_total'], row['roi_percent']])                   response = HttpResponse(buffer.getvalue(), content_type='text/csv')                   response['Content-Disposition'] = 'attachment; filename="investor_roi.csv"'                   return response                      return Response({'roi': payload})                     class TopLabelsView(TemplateView):
           template_name = 'tokens/top_labels.html'
       
           def get_context_data(self, **kwargs):
               context = super().get_context_data(**kwargs)
               labels = Label.objects.all().order_by('-popularity_score', '-profitability_score', '-cash_balance')
               context['labels'] = labels
               return context
       
       
       class RegisterView(APIView):           permission_classes = [AllowAny]           authentication_classes = []                  def post(self, request):               serializer = RegistrationSerializer(data=request.data)               serializer.is_valid(raise_exception=True)               user = serializer.save()               return Response({'detail': 'user created', 'user': UserSerializer(user).data}, status=status.HTTP_201_CREATED)                     class PasswordResetView(APIView):           permission_classes = [AllowAny]           authentication_classes = []                  def post(self, request):               serializer = PasswordResetSerializer(data=request.data)               serializer.is_valid(raise_exception=True)               user = serializer.save()               new_password = serializer.plain_password or serializer.validated_data.get('new_password')               tg_sent = False               bot_token = getattr(settings, 'TELEGRAM_BOT_TOKEN', '')               bot_username = getattr(settings, 'TELEGRAM_BOT_USERNAME', '@GraphBotGleb_bot')               chat_id = (serializer.validated_data.get('telegram_chat_id') or '').strip()               if bot_token and chat_id:                   text = (                       f'TOCKENS: пароль обновлён для {user.username}.\n'                       f'Новый пароль: {new_password}'                   )                   tg_sent = send_telegram_message(bot_token=bot_token, chat_id=chat_id, text=text)                      if not tg_sent:                   return Response(                       {                           'detail': (                               f'Не удалось отправить пароль в Telegram. '                               f'Проверьте chat_id и бота {bot_username}.'                           ),                           'username': user.username,                           'telegram_sent': False,                       },                       status=status.HTTP_503_SERVICE_UNAVAILABLE,                   )               return Response(                   {                       'detail': 'Пароль обновлён',                       'username': user.username,                       'telegram_sent': tg_sent,                       'bot': bot_username,                   }               )       
       
       class MeView(APIView):
           permission_classes = [IsAuthenticated]
       
           def get(self, request):
               user = request.user
               profile = getattr(user, 'userprofile', None)
               data = UserSerializer(user).data
               if profile:
                   data['role'] = profile.role
                   data['issuer_id'] = profile.issuer_id
                   data['label_id'] = profile.label_id
                   data['investor_id'] = profile.investor_id
               return Response(data)
       
       
       class IssuerDashboard(APIView):
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def get(self, request):
               profile = request.user.userprofile
               issuer = profile.issuer
               tokens = Token.objects.filter(issuer=issuer)
               holdings = Holding.objects.filter(token__in=tokens)
               data = {
                   'issuer': IssuerSerializer(issuer).data,
                   'tokens': TokenSerializer(tokens, many=True).data,
                   'holdings': HoldingSerializer(holdings, many=True).data,
               }
               return Response(data)
       
       
       class LabelDashboard(APIView):
           permission_classes = [IsAuthenticated, IsLabel]
       
           def get(self, request):
               profile = request.user.userprofile
               label = profile.label
               holdings = Holding.objects.filter(label=label)
               data = {
                   'label': LabelSerializer(label).data,
                   'holdings': HoldingSerializer(holdings, many=True).data,
               }
               return Response(data)
       
       
       class InvestorDashboard(APIView):
           permission_classes = [IsAuthenticated, IsInvestor]
       
           def get(self, request):
               profile = request.user.userprofile
               investor = profile.investor
               context = super().get_context_data(**kwargs)
               context.update({
                   'investor': investor,
                   'labels': Label.objects.all().order_by('name'),
               })
               return context
       
       
       class EmitterTokenListView(APIView):
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def get(self, request):
               issuer = request.user.userprofile.issuer
               tokens = Token.objects.filter(issuer=issuer)
               return Response({'tokens': TokenSerializer(tokens, many=True).data})
       
       
       class EmitterTokenCreateView(APIView):
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def post(self, request):
               serializer = TokenCreateSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               issuer = request.user.userprofile.issuer
               data = serializer.validated_data
               token = Token.objects.create(
                   issuer=issuer,
                   name=data['name'],
                   symbol=data['symbol'],
                   description=data.get('description', ''),
                   max_supply=data.get('max_supply'),
                   base_price=data['base_price'],
                   price=data['base_price'],
               )
               initial_amount = data.get('initial_amount') or Decimal('0')
               if initial_amount > 0:
                   if token.max_supply is not None and initial_amount > token.max_supply:
                       return Response({'detail': 'Initial amount exceeds max supply'}, status=status.HTTP_400_BAD_REQUEST)
                   token.total_minted = initial_amount
                   token.save()
                   Emission.objects.create(
                       token=token,
                       issuer=issuer,
                       amount=initial_amount,
                       price_per_token=data.get('emission_price') or data['base_price'],
                       comment=data.get('emission_comment', 'Initial emission'),
                   )
               return Response(TokenSerializer(token).data, status=status.HTTP_201_CREATED)
       
       
       class EmitterDealView(APIView):
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def get(self, request):
               issuer = request.user.userprofile.issuer
               deals = DealEmitterLabel.objects.filter(emitter=issuer).select_related('token', 'label').order_by('-created_at')
               serializer = DealEmitterLabelSerializer(deals, many=True)
               total = sum((d.amount or Decimal('0')) * (d.price_per_token or Decimal('0')) for d in deals)
               return Response({'deals': serializer.data, 'total_volume': float(total)})
       
           def post(self, request):
               serializer = EmitterDealSerializer(data=request.data)
               serializer.is_valid(raise_exception=True)
               issuer = request.user.userprofile.issuer
               token = get_object_or_404(Token, pk=serializer.validated_data['token_id'], issuer=issuer)
               label = get_object_or_404(Label, pk=serializer.validated_data['label_id'])
               amount = serializer.validated_data['amount']
               price = serializer.validated_data['price_per_token']
               total = amount * price
               if token.max_supply and token.total_minted + amount > token.max_supply:
                   return Response({'detail': 'Exceeds token supply'}, status=status.HTTP_400_BAD_REQUEST)
               if label.cash_balance < total:
                   return Response({'detail': 'Label has insufficient funds'}, status=status.HTTP_400_BAD_REQUEST)
       
               with transaction.atomic():
                   token.total_minted += amount
                   token.price = price
                   token.save()
       
                   label.cash_balance -= total
                   label.save()
                   issuer.cash_balance += total
                   issuer.save()
       
                   deal = DealEmitterLabel.objects.create(
                       token=token,
                       emitter=issuer,
                       label=label,
                       amount=amount,
                       price_per_token=price,
                   )
       
                   balance, _ = LabelBalance.objects.select_for_update().get_or_create(
                       label=label,
                       token=token,
                       defaults={'amount': Decimal('0')}
                   )
                   balance.amount += amount
                   balance.save()
               return Response(DealEmitterLabelSerializer(deal).data, status=status.HTTP_201_CREATED)
       
       
       class EmitterLabelRequestListView(APIView):
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def get(self, request):
               issuer = request.user.userprofile.issuer
               orders = TokenOrder.objects.filter(
                   issuer=issuer,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                   status__in=[TokenOrder.STATUS_NEW, TokenOrder.STATUS_WAIT_PAYMENT],
               ).select_related('token', 'label').order_by('-created_at')
               serializer = EmitterLabelOrderSerializer(orders, many=True)
               return Response({
                   'requests': serializer.data,
                   'pending_new': orders.filter(status=TokenOrder.STATUS_NEW).count(),
                   'awaiting_payment': orders.filter(status=TokenOrder.STATUS_WAIT_PAYMENT).count(),
               })
       
       
       class EmitterLabelRequestActionView(APIView):
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def post(self, request, pk, action):
               issuer = request.user.userprofile.issuer
               order = get_object_or_404(
                   TokenOrder.objects.select_related('token', 'label'),
                   pk=pk,
                   issuer=issuer,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
               )
               if order.status in [TokenOrder.STATUS_REJECTED, TokenOrder.STATUS_FILLED]:
                   return Response({'detail': 'Заявка уже обработана'}, status=status.HTTP_400_BAD_REQUEST)
       
               if action == 'reject':
                   order.status = TokenOrder.STATUS_REJECTED
                   order.processed_at = timezone.now()
                   order.save(update_fields=['status', 'processed_at'])
                   return Response({'detail': 'request rejected'})
       
               if action != 'approve':
                   return Response({'detail': 'Unsupported action'}, status=status.HTTP_400_BAD_REQUEST)
       
               if order.status != TokenOrder.STATUS_NEW:
                   return Response({'detail': 'Запрос уже подтверждён'}, status=status.HTTP_400_BAD_REQUEST)
       
               order.status = TokenOrder.STATUS_WAIT_PAYMENT
               order.processed_at = timezone.now()
               order.save(update_fields=['status', 'processed_at'])
               return Response({'detail': 'request approved'})
       
       
       class EmitterLabelRequestCounterView(APIView):
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def get(self, request):
               issuer = request.user.userprofile.issuer
               pending = TokenOrder.objects.filter(
                   issuer=issuer,
                   order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                   status=TokenOrder.STATUS_NEW,
               ).count()
               return Response({'pending': pending})
       
       
       class BaseIndexView(APIView):           """График базовой цены токена эмитента."""                  permission_classes = [IsAuthenticated, IsIssuer]                  def get(self, request):               profile = request.user.userprofile               issuer = profile.issuer               date_from = _parse_report_date(request.query_params.get('date_from'))               date_to = _parse_report_date(request.query_params.get('date_to'))                      deals = DealEmitterLabel.objects.filter(token__issuer=issuer)               if date_from:                   deals = deals.filter(created_at__date__gte=date_from)               if date_to:                   deals = deals.filter(created_at__date__lte=date_to)               deals = deals.select_related('token').order_by('created_at')                      history = []               total_quantity = Decimal('0')               total_revenue = Decimal('0')               for deal in deals:                   qty = deal.amount or Decimal('0')                   price = deal.price_per_token or Decimal('0')                   total_quantity += qty                   total_revenue += qty * price                   if total_quantity > 0:                       index_price = total_revenue / total_quantity                   else:                       index_price = Decimal('0')                   history.append({                       'timestamp': deal.created_at,                       'price': index_price.quantize(Decimal('0.00000001')),                   })                      if not history:                   token = Token.objects.filter(issuer=issuer).order_by('created_at').first()                   fallback_price = token.price if token else Decimal('0')                   fallback_timestamp = token.created_at if token else timezone.now()                   history.append({                       'timestamp': fallback_timestamp,                       'price': fallback_price or Decimal('0'),                   })                      if request.query_params.get('export') == 'csv':                   buffer = io.StringIO()                   writer = csv.writer(buffer)                   writer.writerow(['timestamp', 'base_index_price'])                   for point in history:                       writer.writerow([point['timestamp'].isoformat(), float(point['price'])])                   response = HttpResponse(buffer.getvalue(), content_type='text/csv')                   response['Content-Disposition'] = 'attachment; filename="emitter_base_index.csv"'                   return response                      payload = {                   'history': [                       {                           'timestamp': point['timestamp'].isoformat(),                           'price': float(point['price']),                       }                       for point in history                   ]               }               return Response(payload)                     class LabelIndexView(APIView):
           """Средневзвешенная цена покупок для каждого лейбла."""
       
           permission_classes = [IsAuthenticated, IsIssuer]
       
           def get(self, request):
               profile = request.user.userprofile
               issuer = profile.issuer
       
               orders = (
                   TokenOrder.objects.filter(
                       token__issuer=issuer,
                       order_type=TokenOrder.TYPE_LABEL_PURCHASE,
                       label__isnull=False,
                   )
                   .select_related('label')
                   .order_by('label_id', 'created_at')
               )
       
               label_map = {}
               for order in orders:
                   label_id = order.label_id
                   entry = label_map.setdefault(label_id, {
                       'label_id': label_id,
                       'label_name': order.label.name if order.label else '—',
                       'history': [],
                       'total_qty': Decimal('0'),
                       'total_rev': Decimal('0'),
                   })
                   qty = order.quantity or Decimal('0')
                   price = order.price_per_unit or Decimal('0')
                   entry['total_qty'] += qty
                   entry['total_rev'] += qty * price
                   if entry['total_qty'] > 0:
                       index_price = entry['total_rev'] / entry['total_qty']
                   else:
                       index_price = Decimal('0')
                   entry['history'].append({
                       'timestamp': order.created_at,
                       'price': index_price.quantize(Decimal('0.00000001')),
                   })
       
               labels_payload = []
               for label_id, data in label_map.items():
                   labels_payload.append({
                       'label_id': label_id,
                       'label_name': data['label_name'],
                       'history': [
                           {
                               'timestamp': point['timestamp'].isoformat(),
                               'price': float(point['price']),
                           }
                           for point in data['history']
                       ]
                   })
       
               labels_payload.sort(key=lambda item: item['label_name'])
       
               return Response({'labels': labels_payload})
       
       
       
       
       
       
       class OpenAPISpecView(APIView):           permission_classes = [AllowAny]                  def get(self, request):               spec_path = Path(settings.BASE_DIR) / 'docs' / 'openapi.yaml'               if not spec_path.exists():                   return Response({'detail': 'OpenAPI spec not found'}, status=status.HTTP_404_NOT_FOUND)               return FileResponse(spec_path.open('rb'), content_type='application/yaml')                     class SwaggerDocsView(TemplateView):           template_name = 'tokens/swagger_docs.html'       
       
       
       
       
       
       
       
       
       ```
