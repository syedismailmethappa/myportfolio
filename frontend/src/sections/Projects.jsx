import site from '../data/site'
import Container from '../components/Container'
import ProjectCard from '../components/ProjectCard'
import Reveal from '../components/Reveal'
import SectionHeading from '../components/SectionHeading'

export default function Projects() {
  return (
    <section id="projects" className="section scroll-mt-24" aria-labelledby="projects-heading">
      <Container>
        <SectionHeading
          id="projects-heading"
          index="03"
          eyebrow="Projects"
          title="Selected work"
          text="Each card is driven by src/data/site.js. Add a GitHub URL, a live demo URL, or a screenshot path when you have them."
        />
        <div className="mt-10 grid gap-5 lg:grid-cols-2">
          {site.projects.map((project, index) => (
            <Reveal key={project.id} delay={index * 0.05} className={project.featured ? 'h-full lg:col-span-2' : 'h-full'}>
              <ProjectCard project={project} />
            </Reveal>
          ))}
        </div>
      </Container>
    </section>
  )
}
