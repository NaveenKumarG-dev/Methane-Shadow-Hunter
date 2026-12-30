function Orbit() {
  return (
    <svg viewBox="0 0 320 210" aria-hidden="true" fill="none" stroke="currentColor">
      <g strokeOpacity=".38">
        <circle cx="183" cy="273" r="151" />
        <ellipse cx="183" cy="273" rx="97" ry="151" />
        <ellipse cx="183" cy="273" rx="35" ry="151" />
        <ellipse cx="183" cy="143" rx="77" ry="16" />
        <ellipse cx="183" cy="187" rx="124" ry="30" />
        <path d="M10 183Q162 5 308 97" strokeDasharray="5 6" />
      </g>
      <g transform="translate(130 75) rotate(-23)" strokeWidth="2" strokeLinejoin="round">
        <path d="M-23 0H23M-12-16H12V16H-12ZM-71-12H-23V12H-71ZM23-12H71V12H23Z" fill="#142c3c" />
        <path d="M-55-12V12M-39-12V12M39-12V12M55-12V12M-71 0H-23M23 0H71" />
        <path d="M0 16V26M-12 26Q0 14 12 26ZM0 26V32" />
      </g>
    </svg>
  )
}

export default function Landing() {
  return (
    <main>
      <header>
        <img src="/favicon.svg" width="36" height="36" alt="" />
        <strong>Methane Shadow Hunter</strong>
        <span>Offline</span>
      </header>
      <section>
        <div>
          <h1>Monitoring paused</h1>
          <p>We’re reviewing the data behind earlier results. Please set aside any previous reports or alerts until the review is complete.</p>
        </div>
        <Orbit />
      </section>
      <dl>
        <div><dt>Methane concentration</dt><dd>Unavailable</dd></div>
        <div><dt>Observation source</dt><dd>Unavailable</dd></div>
        <div><dt>Observation time</dt><dd>Unavailable</dd></div>
        <div><dt>Source attribution</dt><dd>Unknown</dd></div>
        <div><dt>Reports and alerts</dt><dd>Suspended</dd></div>
      </dl>
      <footer>Sign-in, data collection and downloads are disabled during the review.</footer>
    </main>
  )
}
