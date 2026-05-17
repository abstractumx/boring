/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the file structure, or explicitly defined here.

 Create as many sidebars as you want.
 */

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    {
      type: 'category',
      label: '🏛️ Boring DAO',
      items: [
        'boringdao/README',
        'boringdao/organization',
      ],
    },
    {
      type: 'category',
      label: '🍕 PizzaForge',
      items: [
        'pizzaforge/README',
        'pizzaforge/architecture',
        'pizzaforge/archive',
      ],
    },
  ],
};

module.exports = sidebars;
