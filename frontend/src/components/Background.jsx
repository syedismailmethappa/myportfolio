import ParticleField from './ParticleField'

export default function Background() {
  return (
    <div className="pointer-events-none fixed inset-0 z-0 overflow-hidden bg-[linear-gradient(to_right,rgba(148,163,184,0.07)_1px,transparent_1px),linear-gradient(to_bottom,rgba(148,163,184,0.07)_1px,transparent_1px)] bg-[size:72px_72px] [mask-image:radial-gradient(ellipse_at_center,black,transparent_78%)]">
      <div className="absolute -left-24 top-[-6rem] h-80 w-80 rounded-full bg-red-700/15 blur-3xl dark:bg-red-700/25" />
      <div className="absolute right-[-4rem] top-0 h-96 w-96 rounded-full bg-red-500/10 blur-3xl dark:bg-red-500/15" />
      <div className="absolute bottom-[-4rem] left-1/3 h-80 w-80 rounded-full bg-red-900/10 blur-3xl dark:bg-red-900/20" />
      <ParticleField />
    </div>
  )
}
