/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Boring DAO',
  tagline: 'Decentralized governance with AI-powered treasury management',
  favicon: 'img/favicon.ico',
  url: 'https://boringdao.example.com',
  baseUrl: '/',
  organizationName: 'boringdao',
  projectName: 'docs',
  onBrokenLinks: 'warn',
  onBrokenMarkdownLinks: 'warn',
  i18n: {
    defaultLocale: 'en',
    locales: ['en'],
  },
  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: require.resolve('./sidebars.js'),
          editUrl: 'https://github.com/boringdao/docs/tree/main/',
        },
        blog: {
          showReadingTime: true,
          editUrl: 'https://github.com/boringdao/docs/tree/main/',
        },
        theme: {
          customCss: require.resolve('./src/css/custom.css'),
        },
      }),
    ],
  ],
  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      image: 'img/boringdao-social-card.jpg',
      navbar: {
        title: '🍕 Boring DAO',
        logo: {
          alt: 'Boring DAO Logo',
          src: 'img/logo.svg',
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'tutorialSidebar',
            position: 'left',
            label: 'Docs',
          },
          {
            href: 'https://github.com/boringdao',
            label: 'GitHub',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Documentation',
            items: [
              {
                label: 'Boring DAO Overview',
                to: '/docs/boringdao',
              },
              {
                label: 'PizzaForge Architecture',
                to: '/docs/pizzaforge',
              },
            ],
          },
          {
            title: 'Community',
            items: [
              {
                label: 'GitHub',
                href: 'https://github.com/boringdao',
              },
              {
                label: 'Discord',
                href: 'https://discord.gg/boringdao',
              },
            ],
          },
        ],
        copyright: `Built with 🍕 by Boring DAO. © ${new Date().getFullYear()}.`,
      },
      prism: {
        theme: require('prism-react-renderer/themes/dracula'),
        darkTheme: require('prism-react-renderer/themes/dracula'),
      },
    }),
};

module.exports = config;
