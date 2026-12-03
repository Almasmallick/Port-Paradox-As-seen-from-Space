import { lazy, Suspense, useEffect } from 'react'
import { BrowserRouter, Route, Routes, useLocation } from 'react-router'
import { SiteFooter, SiteNav } from './components/Chrome'
import Home from './pages/Home'
import { NotFound } from './pages/Pending'
import { ports } from './lib/data'

// Research pages load on demand: the map carries ~0.4 MB of geometry, profiles and exhibits their tables.
const Ports = lazy(() => import('./pages/Ports'))
const PortProfile = lazy(() => import('./pages/PortProfile'))
const Compare = lazy(() => import('./pages/Compare'))
const Exhibit = lazy(() => import('./pages/Exhibits').then((m) => ({ default: m.Exhibit })))
const ResearchIndex = lazy(() => import('./pages/Exhibits').then((m) => ({ default: m.ResearchIndex })))
const FutureReadiness = lazy(() => import('./pages/FutureReadiness'))
const Methodology = lazy(() => import('./pages/Methodology'))

const SITE = 'The Port Paradox, Seen from Space'
const TITLES: Record<string, string> = {
  '/ports': 'Explore the 12 major ports', '/compare': 'Compare ports', '/research': 'The research in seven exhibits',
  '/paradox': 'The cargo paradox', '/outlook': 'The 2030 outlook', '/future': 'Future readiness', '/data': 'Data and methodology',
  '/research/cargo': 'The cargo paradox', '/research/operations': 'Operational efficiency', '/research/finance': 'Financial strength',
  '/research/mumbai': 'The Mumbai financial case', '/research/satellite': 'The satellite check', '/research/capacity': 'Capacity', '/research/outlook': 'The 2030 outlook',
}

/** One descriptive <title> per route (SPA: set on navigation). */
function RouteTitle() {
  const { pathname } = useLocation()
  useEffect(() => {
    const port = pathname.startsWith('/ports/') ? ports.find((p) => p.code === pathname.slice(7)) : undefined
    const t = port ? `${port.name} port profile` : TITLES[pathname]
    document.title = t ? `${t} | ${SITE}` : SITE
  }, [pathname])
  return null
}

const Loading = () => (
  <main id="main" className="pending">
    <div className="container">
      <p className="pending__note">Loading</p>
    </div>
  </main>
)

export default function App() {
  return (
    <BrowserRouter>
      <RouteTitle />
      <SiteNav />
      <Suspense fallback={<Loading />}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/ports" element={<Ports />} />
          <Route path="/ports/:code" element={<PortProfile />} />
          <Route path="/compare" element={<Compare />} />
          <Route path="/research" element={<ResearchIndex />} />
          <Route path="/research/:exhibit" element={<Exhibit />} />
          <Route path="/paradox" element={<Exhibit slug="cargo" />} />
          <Route path="/outlook" element={<Exhibit slug="outlook" />} />
          <Route path="/future" element={<FutureReadiness />} />
          <Route path="/data" element={<Methodology />} />
          <Route path="*" element={<NotFound />} />
        </Routes>
      </Suspense>
      <SiteFooter />
    </BrowserRouter>
  )
}
