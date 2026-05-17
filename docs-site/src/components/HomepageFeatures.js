import React from 'react';
import clsx from 'clsx';
import styles from './HomepageFeatures.module.css';

const FeatureList = [
  {
    title: '🏛️ Boring DAO',
    description: (
      <>
        Decentralized governance protocol with AI-powered treasury management.
        Executive council, specialized agents, and comprehensive decision-making.
      </>
    ),
  },
  {
    title: '🍕 PizzaForge',
    description: (
      <>
        Autonomous multi-agent coding system. Manage code delivery, resource
        optimization, and AI collaboration at scale.
      </>
    ),
  },
  {
    title: '⚡ Real-Time Governance',
    description: (
      <>
        Live dashboards, protocol conversations, and executive decision-making.
        Monitor budgets, security, and risk in real-time.
      </>
    ),
  },
];

function Feature({title, description}) {
  return (
    <div className={clsx('col col--4')}>
      <div className="text--center padding-horiz--md">
        <h3>{title}</h3>
        <p>{description}</p>
      </div>
    </div>
  );
}

export default function HomepageFeatures() {
  return (
    <section className={styles.features}>
      <div className="container">
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>
      </div>
    </section>
  );
}
