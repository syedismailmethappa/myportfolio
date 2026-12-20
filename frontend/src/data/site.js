/**
 * Personal content for the whole site.
 * Update this file to change your name, links, portrait, projects, skills, and timeline.
 *
 * Timeline arrays are empty on purpose. Add only real education, work, internships,
 * and certifications. Each entry uses this shape:
 * {
 *   title: 'Role, degree, or certificate',
 *   organization: 'Company, school, or issuer',
 *   location: 'City',
 *   start: '2024',
 *   end: '2025',
 *   summary: 'One or two sentences.',
 * }
 *
 * Project links: set github and demo to full URLs, or leave them as empty strings.
 * Portrait: put an image in frontend/public and set portrait to '/your-photo.jpg'.
 * CV: replace frontend/public/cv.pdf, or change cvUrl.
 */

const site = {
  name: 'SYED ISMAIL METHAPPA',
  role: 'Python Full Stack Developer',
  location: 'Chennai, Tamil Nadu, India',
  email: 'ismailmethappa@gmail.com',
  available: true,
  availabilityLabel: 'Open to opportunities',
  github: 'https://github.com/yourusername',
  linkedin: 'https://www.linkedin.com/in/syed-ismail-methappa-undefined-8a1663457/',
  cvUrl: '/cv.pdf',
  portrait: '/syed-ismail-methappa-portfolio.jpeg',
  intro:
    'I design and ship web applications end to end, from the interface people touch to the APIs and databases underneath.',
  about: {
    summary:
      'I am a Python Full Stack Developer based in India. I build responsive web applications with React and Django, and I care about accessibility, clear structure, and software that stays dependable after launch.',
    journeyTitle: 'Developer journey',
    journey:
      'I enjoy products where the interface and the API are designed together. I start by clarifying the problem, shape the data and the screens around it, and keep the code easy for the next person to change. Replace this paragraph with your own story.',
    objectivesTitle: 'Career objectives',
    objectives: [
      {
        title: 'Clear interfaces',
        text: 'Build screens that stay readable, fast, and accessible on every device.',
      },
      {
        title: 'Reliable APIs',
        text: 'Design backends that are predictable for the people and products that depend on them.',
      },
      {
        title: 'Maintainable code',
        text: 'Leave projects smaller and easier to change than I found them.',
      },
    ],
  },
  skills: {
    frontend: {
      title: 'Frontend',
      summary: 'Layout, interaction, and the details people notice.',
      items: [
        { name: 'HTML', icon: 'Code2' },
        { name: 'CSS', icon: 'Palette' },
        { name: 'JavaScript', icon: 'Braces' },
        { name: 'React', icon: 'Atom' },
        { name: 'Tailwind CSS', icon: 'Wind' },
      ],
    },
    backend: {
      title: 'Backend',
      summary: 'APIs and server-side application logic.',
      items: [
        { name: 'Python', icon: 'TerminalSquare' },
        { name: 'Django', icon: 'Server' },
        { name: 'Django REST Framework', icon: 'Workflow' },
        { name: 'REST APIs', icon: 'Cable' },
      ],
    },
    tools: {
      title: 'Database and Tools',
      summary: 'Data stores and the tools around the work.',
      items: [
        { name: 'PostgreSQL', icon: 'Database' },
        { name: 'MySQL', icon: 'Database' },
        { name: 'SQLite', icon: 'Database' },
        { name: 'Git', icon: 'GitBranch' },
        { name: 'GitHub', icon: 'Github' },
        { name: 'Postman', icon: 'Send' },
      ],
    },
  },
  projects: [
    {
      id: 'instapilot',
      title: 'InstaPilot AI',
      summary:
        'A SaaS product for Instagram direct messages: shared inboxes, reply templates, and a review step before anything is sent.',
      stack: ['React', 'Tailwind CSS', 'Django', 'Django REST Framework', 'PostgreSQL'],
      github: '',
      demo: '',
      image: '',
      accent: ['#7F1D1D', '#EF4444'],
      featured: true,
    },
    {
      id: 'ecommerce',
      title: 'E-commerce Website',
      summary:
        'A full-stack storefront with a product catalog, shopping cart, and checkout, backed by a Django REST API.',
      stack: ['React', 'Django', 'Django REST Framework', 'PostgreSQL'],
      github: '',
      demo: '',
      image: '',
      accent: ['#991B1B', '#DC2626'],
      featured: false,
    },
    {
      id: 'tasks',
      title: 'Task Management Application',
      summary:
        'A CRUD workspace for creating, updating, completing, and removing tasks, with the flow kept obvious.',
      stack: ['React', 'Django', 'Django REST Framework', 'SQLite'],
      github: '',
      demo: '',
      image: '',
      accent: ['#450A0A', '#B91C1C'],
      featured: false,
    },
    {
      id: 'portfolio',
      title: 'Portfolio Website',
      summary:
        'A personal developer site with a 3D hero, a project archive, and a contact form saved through a Django REST API.',
      stack: ['React', 'Tailwind CSS', 'Three.js', 'Django', 'Django REST Framework'],
      github: '',
      demo: '',
      image: '',
      accent: ['#1A0507', '#F87171'],
      featured: false,
    },
  ],
  timeline: {
    note: 'Add your education, work, internships, and certifications in src/data/site.js. Nothing is listed here until you add it.',
    education: [],
    work: [],
    internships: [],
    certifications: [],
  },
}

export default site

export const SECTION_LINKS = [
  { id: 'home', label: 'Home' },
  { id: 'about', label: 'About' },
  { id: 'skills', label: 'Skills' },
  { id: 'projects', label: 'Projects' },
  { id: 'experience', label: 'Experience' },
  { id: 'contact', label: 'Contact' },
]
