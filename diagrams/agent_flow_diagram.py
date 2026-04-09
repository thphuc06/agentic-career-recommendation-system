#!/usr/bin/env python3
"""Agent communication diagram for Career DNA Vietnam Platform.

Render:
    python agent_flow_diagram.py
"""

from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.analytics import AmazonOpensearchService
from diagrams.aws.database import Dynamodb
from diagrams.aws.integration import EventbridgeScheduler
from diagrams.onprem.client import User
from diagrams.onprem.compute import Server
from diagrams.onprem.database import PostgreSQL


OUTPUT_PATH = Path(__file__).with_name("career-dna-agent-flow")

GRAPH_ATTR = {
    "pad": "0.5",
    "nodesep": "1.0",
    "ranksep": "1.15",
    "splines": "ortho",
    "concentrate": "true",
    "overlap": "false",
}


def event_edge(label: str, *, constraint: str = "true", style: str = "solid") -> Edge:
    return Edge(
        label=label,
        color="#8B95A7",
        fontcolor="#5F6B7A",
        style=style,
        minlen="1",
        constraint=constraint,
    )


with Diagram(
    "Career DNA Agent Communication Flow",
    filename=str(OUTPUT_PATH),
    show=False,
    direction="TB",
    graph_attr=GRAPH_ATTR,
):
    with Cluster("Actors"):
        candidate = User("B2C user\nstudent / graduate /\nswitcher")
        recruiter = User("B2B recruiter")

    with Cluster("Entry Points"):
        chat_agent = Server("Chat Agent\n24/7 Vietnamese RAG")
        checkin_agent = Server("Check-in Agent\n3-month follow-up")
        supervisor = Server("Supervisor Agent\nroute + aggregate")

        candidate >> event_edge("start chat / assessment request") >> chat_agent
        candidate >> event_edge("request recommendation") >> supervisor
        chat_agent >> event_edge("escalate to specialist routing", constraint="false", style="dashed") >> supervisor

    with Cluster("Profile Build Specialists"):
        psycho = Server("Psychometric Agent\nMBTI / Big Five /\nHolland / EQ")
        skill = Server("Skill Inventory Agent\nCV parse + skill JSON")
        cognitive = Server("Cognitive Agent\nSJT + reasoning eval")
        profile_store = PostgreSQL("Profile + assessment store")

        supervisor >> event_edge("trigger psychometric event") >> psycho
        supervisor >> event_edge("trigger CV parsing event") >> skill
        supervisor >> event_edge("trigger reasoning evaluation") >> cognitive
        psycho >> event_edge("persist assessment output", constraint="false", style="dashed") >> profile_store
        skill >> event_edge("persist skill JSON", constraint="false", style="dashed") >> profile_store
        cognitive >> event_edge("persist reasoning signals", constraint="false", style="dashed") >> profile_store

    with Cluster("Recommendation Specialists"):
        market = Server("Market Agent\njob demand + salary")
        roadmap = Server("Roadmap Agent\n3 / 6 / 12 month plan")
        qa = Server("Policy and QA Agent\nsafety + evidence gate")

        cache = Dynamodb("Chat memory /\nhot cache")
        search = AmazonOpensearchService("OpenSearch\nmarket index")

        supervisor >> event_edge("request market evidence") >> market
        supervisor >> event_edge("draft learning roadmap") >> roadmap
        market >> event_edge("query market index") >> search
        chat_agent >> event_edge("load / save conversation memory", constraint="false", style="dashed") >> cache
        market >> event_edge("cache evidence snapshot", constraint="false", style="dashed") >> cache
        roadmap >> event_edge("safety and evidence review", constraint="false") >> qa
        market >> event_edge("citation and freshness check", constraint="false") >> qa

    with Cluster("Optional B2B Flow"):
        matching = Server("Matching Agent\ncandidate vs JD")
        recruiter >> event_edge("upload JD / target role") >> matching
        matching >> event_edge("load candidate profile", constraint="false", style="dashed") >> profile_store
        matching >> event_edge("request benchmark context", constraint="false", style="dashed") >> market
        matching >> event_edge("culture-fit wording review", constraint="false") >> qa

    with Cluster("Async Follow-up"):
        scheduler = EventbridgeScheduler("EventBridge\nScheduler")
        scheduler >> event_edge("3-month follow-up trigger") >> checkin_agent
        checkin_agent >> event_edge("refresh plan request", constraint="false", style="dashed") >> supervisor

    with Cluster("Delivery"):
        final_output = Server("Final recommendation /\nchat answer / B2B report")

    profile_store >> event_edge("load saved profile state", constraint="false", style="dashed") >> supervisor
    supervisor >> event_edge("assemble final package") >> final_output
    qa >> event_edge("approve release", constraint="false", style="dashed") >> final_output
    final_output >> event_edge("deliver user response", constraint="false", style="dashed") >> candidate
    final_output >> event_edge("deliver employer report", constraint="false", style="dashed") >> recruiter
