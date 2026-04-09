#!/usr/bin/env python3
"""Architecture diagram for Career DNA Vietnam Platform.

Render:
    python architecture_diagram.py
"""

from pathlib import Path

from diagrams import Cluster, Diagram, Edge
from diagrams.aws.compute import Fargate
from diagrams.aws.database import Aurora
from diagrams.aws.integration import Eventbridge, SQS
from diagrams.aws.management import Cloudwatch
from diagrams.aws.ml import Bedrock
from diagrams.aws.network import ALB, CloudFront, Route53
from diagrams.aws.security import Cognito, KMS, SecretsManager, WAF
from diagrams.aws.storage import S3
from diagrams.onprem.client import User
from diagrams.onprem.compute import Server


OUTPUT_PATH = Path(__file__).with_name("career-dna-vietnam-platform-architecture")

GRAPH_ATTR = {
    "pad": "0.45",
    "nodesep": "0.95",
    "ranksep": "1.1",
    "splines": "ortho",
    "concentrate": "true",
    "overlap": "false",
}


def event_edge(label: str) -> Edge:
    return Edge(label=label, color="#7E8A9A", fontcolor="#5E6878", style="solid", minlen="1")


with Diagram(
    "Career DNA Vietnam Platform Architecture",
    filename=str(OUTPUT_PATH),
    show=False,
    direction="LR",
    graph_attr=GRAPH_ATTR,
):
    users = User("Students / graduates /\nswitchers")

    with Cluster("Experience"):
        dns = Route53("career-dna.vn")
        cdn = CloudFront("Web app\n(Amplify / Next.js)")
        waf = WAF("WAF")
        auth = Cognito("Cognito")

        dns >> event_edge("DNS resolution") >> cdn >> event_edge("edge delivery / static assets") >> waf
        users >> event_edge("open app / browse site") >> cdn
        users >> event_edge("sign in / obtain token") >> auth

    with Cluster("Application Platform"):
        alb = ALB("Public ALB")
        spring_api = Fargate("Spring Boot API")
        tool_surface = Server("Tool surface\n(domain APIs)")
        queue = SQS("Recommendation jobs")
        scheduler = Eventbridge("EventBridge")

        cdn >> event_edge("API request / SSR traffic") >> alb >> event_edge("forward request") >> spring_api
        auth >> event_edge("JWT / identity claims") >> spring_api
        spring_api >> event_edge("publish recommendation job") >> scheduler >> event_edge("fan out async job") >> queue
        spring_api >> event_edge("approved domain tool calls") >> tool_surface

    with Cluster("Data and Knowledge"):
        app_db = Aurora("Aurora PostgreSQL\napp data")
        object_store = S3("S3\nCVs, reports,\ncontent")
        market_store = S3("Curated market\nsources")
        kb = Bedrock("Knowledge Base")
        vector_store = Aurora("Aurora PG\nvector store")

        spring_api >> event_edge("persist users / assessments / reports") >> app_db
        spring_api >> event_edge("store CVs and exported PDFs") >> object_store
        market_store >> event_edge("ingest curated market sources") >> kb >> event_edge("sync embeddings / retrieval index") >> vector_store

    with Cluster("AI and Recommendation Engine"):
        agent_runtime = Bedrock("AgentCore Runtime\nPython + Strands")
        agent_graph = Server(
            "Strands agent graph\n\nsupervisor\nassessment\nmatching\nmarket intel\nlearning plan\nresume coach\nQA / safety"
        )
        models = Bedrock("Bedrock models")
        guardrails = Bedrock("Guardrails")
        agent_fallback = Fargate("Fallback agent runtime")

        queue >> event_edge("run recommendation job") >> agent_runtime >> event_edge("execute Strands graph") >> agent_graph
        agent_graph >> event_edge("model inference") >> models
        agent_graph >> event_edge("policy validation") >> guardrails
        agent_fallback >> event_edge("fallback execution") >> agent_graph

    with Cluster("Security and Operations"):
        secrets = SecretsManager("Secrets Manager")
        kms = KMS("KMS")
        observability = Cloudwatch("CloudWatch /\nAgent observability")

        spring_api >> event_edge("load secrets") >> secrets
        spring_api >> event_edge("encrypt data") >> kms
        spring_api >> event_edge("emit app metrics / traces") >> observability
        agent_runtime >> event_edge("emit agent traces / tool latency") >> observability
        agent_fallback >> event_edge("emit fallback telemetry") >> observability

    agent_graph >> event_edge("invoke tool APIs") >> tool_surface
    agent_graph >> event_edge("retrieve evidence / context") >> kb
    agent_graph >> event_edge("write back approved results") >> spring_api
