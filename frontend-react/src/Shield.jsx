// Decorative instrument dial. None of the tick marks represent measured values.
const crest = 'M0 -101 Q44 -75 86 -67 L86 -11 Q86 66 0 109 Q-86 66 -86 -11 L-86 -67 Q-44 -75 0 -101Z'
const ticks = Array.from({ length: 120 }, (_, i) => (
  <path key={i} transform={`rotate(${i * 3})`} d={i % 5 ? 'M0 -158v4' : 'M0 -158v9'} opacity={i % 5 ? .36 : .85} />
))

export default function Shield({ state }) {
  return (
    <svg className="shield" viewBox="-240 -220 480 440" aria-hidden="true" fill="none">
      <defs>
        <radialGradient id="halo">
          <stop stopColor="#09f8c8" stopOpacity=".32"/>
          <stop offset=".64" stopColor="#0dd9bb" stopOpacity=".09"/>
          <stop offset="1" stopColor="#0dd9bb" stopOpacity="0"/>
        </radialGradient>
        <linearGradient id="metal" x2=".85" y2="1">
          <stop stopColor="#17ab9c"/>
          <stop offset=".24" stopColor="#b5fff0"/>
          <stop offset=".44" stopColor="#27d8ba"/>
          <stop offset=".65" stopColor="#0b716f"/>
          <stop offset=".82" stopColor="#75fce0"/>
          <stop offset="1" stopColor="#169c94"/>
        </linearGradient>
        <linearGradient id="glass" x1=".1" y1="0" x2=".75" y2="1">
          <stop stopColor="#207d79"/><stop offset=".42" stopColor="#0b4347"/>
          <stop offset=".78" stopColor="#082c36"/><stop offset="1" stopColor="#0b6c65"/>
        </linearGradient>
        <linearGradient id="shine" x2=".35" y2="1">
          <stop stopColor="#8affdf" stopOpacity=".26"/><stop offset="1" stopColor="#42efcc" stopOpacity=".01"/>
        </linearGradient>
        <filter id="glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="7"/></filter>
      </defs>
      <circle r="240" fill="url(#halo)" />
      <g stroke="currentColor">
        <circle r="211" opacity=".13"/>
        <circle r="185" opacity=".27" strokeDasharray="2 6"/>
        <circle r="165" opacity=".24"/>
        <circle r="136" opacity=".37"/>
        <circle r="123" opacity=".14"/>
        <g opacity=".71">{ticks}</g>
        <path d="M-238 0H-174M174 0H238M0 -220V-174M0 174V220" opacity=".4" />
        <path d="M-172 0h14M158 0h14M0 -172v14M0 158v14" strokeWidth="2" />
        <circle r="136" strokeDasharray="78 349.26" strokeDashoffset="178" strokeWidth="2"/>
      </g>
      <g fill="currentColor">
        {[[146,-77],[-146,77],[87,158],[-87,-158]].map(([x,y]) => (
          <g key={x} transform={`translate(${x},${y})`}>
            <circle r="9" opacity=".14"/><circle r="3.1" />
          </g>
        ))}
      </g>
      <g strokeLinejoin="round">
        <path d={crest} stroke="#0bd4b0" strokeWidth="10" opacity=".45" filter="url(#glow)"/>
        <path d={crest} transform="translate(0 4)" stroke="#065d54" strokeWidth="6"/>
        <path d={crest} stroke="url(#metal)" strokeWidth="5" fill="url(#glass)"/>
        <path d={crest} transform="scale(.9)" stroke="url(#metal)" strokeWidth="1.5"/>
        <path d="M0 -89Q39 -66 76 -59V-10Q76 58 0 96Z" fill="url(#shine)"/>
        <path d="M0 -89Q-39 -66 -76 -59V-10Q-76 58 0 96Z" fill="url(#shine)" opacity=".57"/>
      </g>
      <g stroke="#96ffe7" strokeLinecap="round" strokeLinejoin="round" strokeWidth="10">
        {state === 'connected' ? <path d="M-32 -3l22 22 43-47"/> :
         state === 'error' ? <path d="M0 -30v30 M0 20v1"/> :
         state === 'pending' ? <path d="M-25 -3h1 M0 -3h1 M25 -3h1"/> :
         <path d="M-26 -3H26"/>}
      </g>
    </svg>
  )
}
