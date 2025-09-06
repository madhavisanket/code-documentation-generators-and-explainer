import React from 'react';
import Layout from '@theme/Layout';
import Link from '@docusaurus/Link';

export default function NotFound() {
  return (
    <Layout title="Page Not Found">
      <main className="container margin-vert--xl">
        <div className="row">
          <div className="col col--8 col--offset-2 text-center">
            <h1 className="hero__title">Oops! Page Not Found</h1>
            <div className="margin-vert--lg">
              <img
                src="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120' viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'%3E%3Ccircle cx='12' cy='12' r='10'%3E%3C/circle%3E%3Cpath d='M16 16s-1.5-2-4-2-4 2-4 2'%3E%3C/path%3E%3Cline x1='9' y1='9' x2='9.01' y2='9'%3E%3C/line%3E%3Cline x1='15' y1='9' x2='15.01' y2='9'%3E%3C/line%3E%3C/svg%3E"
                alt="404 Sad Face"
                style={{ margin: '2rem auto' }}
              />
              <p className="hero__subtitle">We couldn't find what you were looking for.</p>
              <p className="padding-vert--md">
                The page you're looking for may have been moved, deleted, or never existed.
                Try searching for content or check out some helpful links below.
              </p>
            </div>
            <div className="row margin-vert--lg">
              <div className="col">
                <h3>Helpful Links</h3>
                <ul className="clean-list" style={{ listStyle: 'none', padding: 0 }}>
                  <li className="padding-vert--sm">
                    <Link className="button button--primary button--lg" to="/">
                      Go to Homepage
                    </Link>
                  </li>
                  <li className="padding-vert--sm">
                    <Link className="button button--secondary button--lg" to="/docs/intro">
                      Documentation
                    </Link>
                  </li>
                  <li className="padding-vert--sm">
                    <Link className="button button--secondary button--lg" to="/docs/example">
                      Examples
                    </Link>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      </main>
    </Layout>
  );
}