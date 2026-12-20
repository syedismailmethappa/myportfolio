import site from '../data/site'
import Container from '../components/Container'
import Reveal from '../components/Reveal'
import SectionHeading from '../components/SectionHeading'
import SkillCard from '../components/SkillCard'

const groups = [site.skills.frontend, site.skills.backend, site.skills.tools]

export default function Skills() {
  return (
    <section id="skills" className="section scroll-mt-24" aria-labelledby="skills-heading">
      <Container>
        <SectionHeading
          id="skills-heading"
          index="02"
          eyebrow="Skills"
          title="What I work with"
          text="The tools behind the interface, the API, and the database. Edit the list in src/data/site.js."
        />
        <div className="mt-10 grid gap-5 lg:grid-cols-3">
          {groups.map((group, index) => (
            <Reveal key={group.title} delay={index * 0.06} className="h-full">
              <SkillCard group={group} />
            </Reveal>
          ))}
        </div>
      </Container>
    </section>
  )
}
