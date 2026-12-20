import { MapPin, Mail } from 'lucide-react'
import site from '../data/site'
import Container from '../components/Container'
import Reveal from '../components/Reveal'
import SectionHeading from '../components/SectionHeading'

function initials(name) {
  return name
    .split(' ')
    .filter(Boolean)
    .slice(0, 2)
    .map((part) => part[0]?.toUpperCase())
    .join('')
}

export default function About() {
  return (
    <section id="about" className="section" aria-labelledby="about-title">
      <Container>
        <div className="grid items-start gap-10 lg:grid-cols-[0.86fr_1.14fr]">
          <div className="about-profile-scene">
            <span className="about-floating-chip about-floating-chip-one" aria-hidden="true">React</span>
            <span className="about-floating-chip about-floating-chip-two" aria-hidden="true">Django</span>
            <Reveal>
              <article className="glass about-profile-card overflow-hidden">
                <div className="relative flex aspect-[3/2] items-center justify-center bg-gradient-to-br from-red-950 via-red-800 to-red-500">
                  {site.portrait ? (
                    <img src={site.portrait} alt={`${site.name} portrait`} className="h-full w-full object-cover" />
                  ) : (
                    <span className="font-display text-7xl font-semibold text-white">{initials(site.name)}</span>
                  )}
                </div>
                <div className="space-y-3 p-6">
                  <h3 className="font-display text-3xl font-semibold">{site.name}</h3>
                  <p className="text-sm text-slate-600 dark:text-slate-300">{site.role}</p>
                  <p className="flex items-center gap-2 text-sm text-slate-600 dark:text-slate-300">
                    <MapPin size={16} aria-hidden="true" /> {site.location}
                  </p>
                  <a className="inline-flex items-center gap-2 text-sm font-medium" href={`mailto:${site.email}`}>
                    <Mail size={16} aria-hidden="true" /> {site.email}
                  </a>
                </div>
              </article>
            </Reveal>
          </div>

          <div>
            <SectionHeading id="about-title" index="01" eyebrow="About" title="About me" text={site.about.summary} />
            <Reveal delay={0.05}>
              <article className="glass mt-8 p-6 sm:p-7">
                <h3 className="font-display text-2xl font-semibold">{site.about.journeyTitle}</h3>
                <p className="mt-3 text-sm leading-7 text-slate-600 dark:text-slate-300">{site.about.journey}</p>
              </article>
            </Reveal>
            <div className="mt-6">
              <h3 className="font-display text-2xl font-semibold">{site.about.objectivesTitle}</h3>
              <div className="mt-4 grid gap-4 sm:grid-cols-3">
                {site.about.objectives.map((item, index) => (
                  <Reveal key={item.title} delay={0.08 * index}>
                    <article className="glass about-objective-card h-full p-5">
                      <p className="text-xs font-semibold uppercase tracking-[0.18em] text-red-700 dark:text-red-300">
                        0{index + 1}
                      </p>
                      <h4 className="mt-3 font-display text-lg font-semibold">{item.title}</h4>
                      <p className="mt-2 text-sm leading-6 text-slate-600 dark:text-slate-400">{item.text}</p>
                    </article>
                  </Reveal>
                ))}
              </div>
            </div>
          </div>
        </div>
      </Container>
    </section>
  )
}
