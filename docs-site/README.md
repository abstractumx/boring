# Boring DAO Documentation Site

This is the documentation site for Boring DAO and PizzaForge, built with [Docusaurus 2](https://docusaurus.io/).

## Installation

```bash
npm install
```

## Local Development

```bash
npm start
```

This command starts a local development server and opens up a browser window. Most changes are reflected live without having to restart the server.

## Build

```bash
npm run build
```

This command generates static content into the `build` directory and can be served using any static contents hosting service.

## Deployment

Using SSH:

```bash
USE_SSH=true npm run deploy
```

Not using SSH:

```bash
GIT_USER=<Your GitHub username> npm run deploy
```

If you are using GitHub pages for hosting, this command is a convenient way to build the website and push to the `gh-pages` branch.

## Structure

```
docs-site/
├── docs/
│   ├── boringdao/          # Boring DAO documentation
│   │   ├── README.md       # Overview
│   │   └── organization.md # Organization structure
│   └── pizzaforge/         # PizzaForge documentation
│       ├── README.md       # Overview
│       ├── architecture.md # Architecture & design
│       └── archive.md      # Pizza archive system
├── src/
│   └── css/                # Custom CSS
├── sidebars.js             # Sidebar configuration
├── docusaurus.config.js    # Docusaurus configuration
└── package.json            # Dependencies
```

## Contributing

To add new documentation:

1. Create a markdown file in the appropriate `docs/` subdirectory
2. Add frontmatter with `sidebar_position` and `title`
3. Update `sidebars.js` if needed
4. Run `npm start` to preview locally

## License

Copyright © 2026 Boring DAO
