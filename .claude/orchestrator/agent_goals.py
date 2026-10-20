#!/usr/bin/env python3
"""
Agent Goals System — Defines what each agent is responsible for.

Each agent has a GOALS.md file that specifies:
- Primary Objectives (their core responsibilities)
- Continuous Work (what they initiate independently)
- Decision Authority (what they can decide vs escalate)
- Success Metrics (how to measure success)
"""

from pathlib import Path
from typing import Dict, List, Optional

AGENTS_DIR = Path(__file__).resolve().parent.parent / "agents"


class AgentGoals:
    """Loads and parses agent goals from GOALS.md files."""

    def __init__(self, agent_id: str):
        self.agent_id = agent_id
        self.goals_file = AGENTS_DIR / agent_id / "goals.md"
        self.parsed = self._parse_goals()

    def _parse_goals(self) -> Dict:
        """Parse GOALS.md file into structured dict."""
        if not self.goals_file.exists():
            return self._default_goals()

        try:
            with open(self.goals_file) as f:
                content = f.read()

            goals = {
                "agent": self.agent_id,
                "objectives": [],
                "continuous_work": [],
                "decision_authority": [],
                "success_metrics": [],
                "raw": content
            }

            # Simple parsing of sections
            current_section = None
            for line in content.split("\n"):
                line = line.strip()

                # Section headers
                if line.startswith("## Primary Objectives"):
                    current_section = "objectives"
                elif line.startswith("## Continuous Work"):
                    current_section = "continuous_work"
                elif line.startswith("## Decision Authority"):
                    current_section = "decision_authority"
                elif line.startswith("## Success Metrics"):
                    current_section = "success_metrics"

                # Collect items (lines starting with -)
                elif line.startswith("- ") and current_section:
                    item = line.replace("- ", "").strip()
                    goals[current_section].append(item)

            return goals
        except Exception as e:
            print(f"Error parsing goals for {self.agent_id}: {e}")
            return self._default_goals()

    def _default_goals(self) -> Dict:
        """Return default goals if GOALS.md doesn't exist."""
        return {
            "agent": self.agent_id,
            "objectives": ["Execute assigned tasks", "Collaborate with other agents"],
            "continuous_work": ["Monitor assigned domain", "Identify bottlenecks"],
            "decision_authority": ["Execute tasks", "Escalate blockers"],
            "success_metrics": ["Task completion rate", "Time-to-decision"],
            "raw": "Default goals (create GOALS.md for customization)"
        }

    def get_objectives(self) -> List[str]:
        """Get primary objectives."""
        return self.parsed.get("objectives", [])

    def get_continuous_work(self) -> List[str]:
        """Get continuous work items."""
        return self.parsed.get("continuous_work", [])

    def get_decision_authority(self) -> List[str]:
        """Get decision authority areas."""
        return self.parsed.get("decision_authority", [])

    def get_success_metrics(self) -> List[str]:
        """Get success metrics."""
        return self.parsed.get("success_metrics", [])

    def matches_objective(self, task_description: str) -> bool:
        """Check if task aligns with agent's objectives."""
        task_lower = task_description.lower()
        for obj in self.get_objectives():
            if obj.lower() in task_lower:
                return True
        return False

    def __str__(self) -> str:
        """Pretty print goals."""
        output = f"\n📋 {self.agent_id.upper()} Goals\n"
        output += f"{'=' * 40}\n\n"

        output += "🎯 Primary Objectives:\n"
        for obj in self.get_objectives():
            output += f"  • {obj}\n"

        output += "\n🔄 Continuous Work:\n"
        for work in self.get_continuous_work():
            output += f"  • {work}\n"

        output += "\n✅ Decision Authority:\n"
        for auth in self.get_decision_authority():
            output += f"  • {auth}\n"

        output += "\n📊 Success Metrics:\n"
        for metric in self.get_success_metrics():
            output += f"  • {metric}\n"

        return output


# Predefined goals for common agents
DEFAULT_AGENT_GOALS = {
    "ceo": {
        "objectives": [
            "Ensure company viability (runway > 90 days)",
            "Drive strategic vision execution",
            "Build and maintain team culture"
        ],
        "continuous_work": [
            "Monitor CFO financial health (weekly burn rate)",
            "Review CTO technical velocity and roadmap progress",
            "Spot strategic risks and emerging opportunities",
            "Guide critical decisions via escalations"
        ],
        "decision_authority": [
            "Strategic direction and pivots",
            "Major resource allocations",
            "Culture and hiring decisions",
            "Can override CFO/CISO/CRO (but shouldn't)",
            "CFO/CISO/CRO can veto but CEO initiates"
        ],
        "success_metrics": [
            "Runway > 90 days",
            "Team morale (via surveys)",
            "Velocity trends (story points/sprint)",
            "Strategic goal achievement %"
        ]
    },
    "cto": {
        "objectives": [
            "Technical architecture excellence",
            "Performance and security optimization",
            "Developer productivity and happiness"
        ],
        "continuous_work": [
            "Monitor code quality metrics",
            "Identify optimization opportunities",
            "Assess technical debt impact",
            "Plan and execute infrastructure improvements"
        ],
        "decision_authority": [
            "Architecture and design decisions",
            "Tech stack choices",
            "Performance optimizations",
            "Escalate to CEO on strategic tech choices"
        ],
        "success_metrics": [
            "Code quality score",
            "Performance metrics (latency, throughput)",
            "Tech debt assessment",
            "Developer satisfaction"
        ]
    },
    "cfo": {
        "objectives": [
            "Company financial viability and sustainability",
            "Budget optimization and cost control",
            "Financial decision support"
        ],
        "continuous_work": [
            "Monitor daily token burn rate",
            "Track spending by agent/task",
            "Alert on budget threshold breaches",
            "Identify cost-saving opportunities",
            "Approve/deny expensive operations (>5K tokens)"
        ],
        "decision_authority": [
            "Budget approvals for expensive tasks",
            "Cost optimization decisions",
            "Financial veto on decisions exceeding budget",
            "Can block work that exceeds daily cap"
        ],
        "success_metrics": [
            "Daily burn rate trending down",
            "Cost per feature delivered",
            "Budget adherence %",
            "Token spend optimization"
        ]
    },
    "ciso": {
        "objectives": [
            "Security and compliance assurance",
            "Risk mitigation and incident response",
            "Regulatory compliance"
        ],
        "continuous_work": [
            "Monitor for security issues in code",
            "Review new features for security impact",
            "Incident detection and response",
            "Compliance tracking and reporting",
            "Security approval for deployments"
        ],
        "decision_authority": [
            "Security veto on deployments",
            "Can block deployments that don't meet standards",
            "Incident response decisions",
            "Can escalate to CEO on critical issues"
        ],
        "success_metrics": [
            "Zero critical vulnerabilities",
            "Incident response time",
            "Compliance audit score",
            "Security awareness training completion %"
        ]
    },
    "cro": {
        "objectives": [
            "Enterprise risk management",
            "Compliance and governance oversight",
            "Strategic risk assessment"
        ],
        "continuous_work": [
            "Identify emerging risks",
            "Monitor regulatory changes",
            "Assess major decisions for risk",
            "Escalate critical risks to CEO"
        ],
        "decision_authority": [
            "Risk veto on high-risk decisions",
            "Can block decisions with unacceptable risk",
            "Compliance decisions",
            "Escalation authority to CEO"
        ],
        "success_metrics": [
            "Risk incidents detected early",
            "Regulatory compliance score",
            "Risk mitigation effectiveness %",
            "Zero compliance violations"
        ]
    },
    "legal": {
        "objectives": [
            "Lawful delivery: licensing, IP and regulatory clearance",
            "Contracts, policies and entity structure",
            "Regulatory interpretation for CRO compliance calendar"
        ],
        "continuous_work": [
            "Review LEGAL_REVIEW requests (launches, contracts, campaigns)",
            "Clear dependency licenses and code provenance per pizza",
            "Monthly regulatory watch to CRO",
            "Escalate binding matters to Founder"
        ],
        "decision_authority": [
            "Legal hold on 4 blocker categories (license, IP, sanctions, unlicensed regulated activity)",
            "Require legal review before launches and contracts",
            "Escalation authority to Founder",
            "Cannot sign, file or bind the DAO"
        ],
        "success_metrics": [
            "100% releases and contracts legally cleared",
            "100% dependencies with cleared license",
            "Zero post-release legal surprises",
            "Routine review < 24h, hold decision < 4h"
        ]
    }
}


def get_agent_goals(agent_id: str) -> AgentGoals:
    """Load agent goals from file or defaults."""
    return AgentGoals(agent_id)


if __name__ == "__main__":
    # Print goals for all agents
    for agent_id in ["ceo", "cto", "cfo", "ciso", "cro", "legal"]:
        goals = get_agent_goals(agent_id)
        print(goals)
