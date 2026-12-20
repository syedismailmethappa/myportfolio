import {
  Atom,
  Braces,
  Cable,
  Code2,
  Database,
  GitBranch,
  Github,
  Palette,
  Send,
  Server,
  TerminalSquare,
  Wind,
  Workflow,
} from 'lucide-react'
import usePrefersReducedMotion from '../hooks/usePrefersReducedMotion'

const ICONS = {
  Atom,
  Braces,
  Cable,
  Code2,
  Database,
  GitBranch,
  Github,
  Palette,
  Send,
  Server,
  TerminalSquare,
  Wind,
  Workflow,
}

export default function SkillCard({ group }) {
  const reduce = usePrefersReducedMotion()

  return (
    <article className="glass flex h-full flex-col p-6 sm:p-7">
      <h3 className="font-display text-2xl font-semibold text-slate-950 dark:text-white">{group.title}</h3>
      <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-400">{group.summary}</p>
      <ul className="mt-6 grid grid-cols-1 gap-3 sm:grid-cols-2">
        {group.items.map((item) => {
          const Icon = ICONS[item.icon] || Code2
          return (
            <li key={item.name}>
              <div className={`skill-pill ${reduce ? 'hover:translate-y-0' : ''}`}>
                <Icon size={16} aria-hidden="true" className="text-red-700 dark:text-red-300" />
                <span>{item.name}</span>
              </div>
            </li>
          )
        })}
      </ul>
    </article>
  )
}
