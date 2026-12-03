import { Link, NavLink } from 'react-router'
import { NAV } from '../site'
import { downloads, manifest } from '../lib/data'

const fileName = (path: string) => path.split('/').pop() ?? path

/** Report / deck links appear only for files approved in release/approved-downloads.json. */
function Downloads() {
  if (downloads.length === 0) return null
  return (
    <ul className="nav__downloads" aria-label="Downloads">
      {downloads.map((d) => (
        <li key={d.path}>
          <a href={`/${d.path}`} download>
            {d.label ?? fileName(d.path)}
          </a>
        </li>
      ))}
    </ul>
  )
}

export function SiteNav() {
  return (
    <header className="nav">
      <a className="skip" href="#main">
        Skip to content
      </a>
      <div className="container nav__inner">
        <Link to="/" className="wordmark" aria-label="The Port Paradox, home">
          The Port Paradox
        </Link>
        <nav aria-label="Main">
          <ul className="nav__links">
            {NAV.map((n) => (
              <li key={n.to}>
                <NavLink to={n.to}>{n.label}</NavLink>
              </li>
            ))}
          </ul>
        </nav>
        <Downloads />
      </div>
    </header>
  )
}

export function SiteFooter() {
  return (
    <footer className="footer">
      <div className="container footer__grid">
        <div className="footer__id">
          <p className="wordmark wordmark--large">The Port Paradox, Seen from Space</p>
          <p className="footer__by">Research by Almas Uddin Mallick</p>
        </div>
        <div className="footer__notes">
          <p>
            An independent research project. It is not a publication of the Government of India, the Ministry of Ports,
            Shipping and Waterways, any port authority or the IMF, and none of them has reviewed it.
          </p>
          <p>
            Figures on this site are generated from the project’s validated outputs; {manifest.claims_verified} report
            figures are re-checked every time the data are rebuilt. Data generated{' '}
            <time dateTime={manifest.generated}>{manifest.generated}</time>.
          </p>
          {downloads.length === 0 && (
            <p>The report and slide deck will be offered here once the licences of the images inside them are confirmed.</p>
          )}
          <p className="footer__attr">
            {manifest.attribution.MoPSW}.
            <br />
            {manifest.attribution['IMF PortWatch']}
          </p>
        </div>
        <nav aria-label="Footer" className="footer__nav">
          <ul>
            {NAV.map((n) => (
              <li key={n.to}>
                <Link to={n.to}>{n.label}</Link>
              </li>
            ))}
          </ul>
        </nav>
        <p className="footer__version">Site preview, stage 3</p>
      </div>
    </footer>
  )
}
