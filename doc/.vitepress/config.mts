import { defineConfig } from 'vitepress'

// https://vitepress.dev/reference/site-config
export default defineConfig({
  title: "Cite Me Docs",
  description: "Document Center for Cite Me project",
  // Serve docs under /docs/ so they integrate into the main site
  base: '/docs/',
  // Output to Next.js public folder so Vercel serves them as static assets
  outDir: '../frontend/public/docs',
  themeConfig: {
    // https://vitepress.dev/reference/default-theme-config
    nav: [
      { text: 'Home', link: '/' },
      { text: 'Software Manual', link: '/software-manual/01-introduction' }
    ],

    sidebar: [
      {
        text: 'Software Manual',
        items: [
          { text: 'Introduction', link: '/software-manual/01-introduction' },
          { text: 'Glossary of Terms', link: '/software-manual/02-glossary' },
          { text: 'System Architecture', link: '/software-manual/03-architecture' },
          { text: 'Backend Design and Implementation', link: '/software-manual/04-backend-design' },
          { text: 'Frontend Design and Implementation', link: '/software-manual/05-frontend-design' },
          { text: 'Data Flow and Processing', link: '/software-manual/06-data-flow' },
          { text: 'External Dependencies and Technologies', link: '/software-manual/07-dependencies' },
          { text: 'Coding Conventions and Design Patterns', link: '/software-manual/08-conventions' },
          { text: 'Testing Strategy', link: '/software-manual/09-testing' },
          { text: 'Installation and Build Guide', link: '/software-manual/10-installation' },
          { text: 'References and Further Documentation', link: '/software-manual/11-references' },
        ]
      }
    ],

    socialLinks: [
      { icon: 'github', link: 'https://github.com/vuejs/vitepress' }
    ]
  }
})
