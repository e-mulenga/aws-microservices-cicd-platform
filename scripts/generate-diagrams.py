#!/usr/bin/env python3
"""Generate architecture/diagrams/*.png (pip install diagrams; needs graphviz `dot`).

Colour convention:
  blue  = consumed from the AWS Enterprise Landing Zone (read via remote state, never recreated)
  amber = created by this repository
  green = disaster recovery
"""
import os
from diagrams import Diagram, Cluster, Edge
from diagrams.aws.compute import Fargate, ECS
from diagrams.aws.network import ELB, VPC, Endpoint, Route53, InternetGateway, PrivateSubnet, PublicSubnet
from diagrams.aws.security import KMS, IAMRole, IAM, CertificateManager
from diagrams.aws.management import Cloudwatch, Organizations, SystemsManager
from diagrams.aws.integration import SNS
from diagrams.aws.storage import S3
from diagrams.aws.general import Users
from diagrams.aws.devtools import Codebuild
from diagrams.onprem.vcs import Github
from diagrams.onprem.ci import GithubActions
from diagrams.aws.compute import ECR

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "architecture", "diagrams")
os.makedirs(OUT, exist_ok=True)
LZ = {"bgcolor": "#E8F0FE", "pencolor": "#1A73E8", "style": "rounded", "fontsize": "13"}
NEW = {"bgcolor": "#FFF4E0", "pencolor": "#FF9900", "style": "rounded", "fontsize": "13"}
DR = {"bgcolor": "#EAF7EA", "pencolor": "#2E7D32", "style": "rounded", "fontsize": "13"}
G = {"fontsize": "20", "pad": "0.5", "nodesep": "0.6", "ranksep": "0.9"}


def d(name, title, direction="LR"):
    return Diagram(title, filename=os.path.join(OUT, name), show=False, direction=direction, graph_attr=G, outformat="png")


with d("executive-architecture", "Microservices CI/CD platform - Executive view"):
    users = Users("Customers")
    dev = Github("Developers\npush to main")
    with Cluster("Landing Zone (consumed)", graph_attr=LZ):
        lz = Organizations("Network, shared ECR,\nOIDC provider and roles, DNS,\ncertificate, alerts")
    with Cluster("af-south-1 platform (created)", graph_attr=NEW):
        pipe = GithubActions("Test, scan, build,\ndeploy with rollback")
        run = Fargate("Web, catalog and\norders microservices")
    users >> run
    dev >> pipe >> run
    lz - Edge(style="dotted") - run

with d("landing-zone-integration", "Landing Zone integration: consumed vs created"):
    with Cluster("Landing Zone (consumed - never recreated)", graph_attr=LZ):
        net = VPC("VPC, private and\npublic subnets")
        ecr = ECR("Shared ECR\nshared-applications")
        oidc = IAM("GitHub OIDC\nprovider and roles")
        dns = Route53("Hosted zone")
        acm = CertificateManager("ACM certificate")
        sns = SNS("Monitoring topic")
        state = S3("Remote state\n(contract_schema_version 2)")
    with Cluster("This repository (created)", graph_attr=NEW):
        clu = ECS("ECS cluster")
        alb = ELB("Application\nload balancer")
        svc = Fargate("Three Fargate\nservices")
        ep = Endpoint("Endpoints if the\nVPC lacks them")
    state >> Edge(label="terraform_remote_state") >> clu
    net >> svc
    net >> alb
    net >> ep
    acm >> alb
    dns >> alb
    ecr >> svc
    sns << Edge(label="alarms") << svc

with d("ci-cd-flow", "CI/CD flow: pull request to production"):
    gh = Github("Pull request\nor push to main")
    with Cluster("GitHub Actions", graph_attr=NEW):
        t = GithubActions("Unit tests\nBandit")
        b = GithubActions("Docker build\nTrivy image scan")
        p = GithubActions("Push\n<service>-<sha>")
    with Cluster("Landing Zone (consumed)", graph_attr=LZ):
        ecr = ECR("Shared ECR")
    with Cluster("Environments (approval gates)", graph_attr=NEW):
        e1 = ECS("dev")
        e2 = ECS("test")
        e3 = ECS("prod")
    gh >> t >> b >> p >> ecr
    p >> Edge(label="LZ OIDC deploy role") >> e1 >> Edge(label="approve") >> e2 >> Edge(label="approve") >> e3

with d("deployment-flow", "Deployment flow: rolling update with automatic rollback", direction="TB"):
    dep = GithubActions("deploy_service.py")
    td = ECS("1. Register new task\ndefinition revision")
    upd = ECS("2. Update service\n(min healthy 100%, max 200%)")
    chk = ELB("3. New tasks pass\ntarget health checks")
    ok = Cloudwatch("Rollout COMPLETED")
    bad = Cloudwatch("FAILED or timeout:\nrestore previous\ntask definition")
    dep >> td >> upd >> chk
    chk >> Edge(label="healthy") >> ok
    chk >> Edge(label="unhealthy", color="red") >> bad

with d("security-architecture", "Security architecture"):
    net = Users("Internet")
    with Cluster("Public subnets", graph_attr=NEW):
        alb = ELB("ALB\nTLS 1.3 policy,\ninvalid headers dropped")
    with Cluster("Private subnets - no NAT, no public IP", graph_attr=NEW):
        sg = Fargate("Tasks: read-only root,\nnon-root user,\ninbound from ALB only")
        ep = Endpoint("ECR, Logs, S3\nendpoints")
    with Cluster("Landing Zone (consumed)", graph_attr=LZ):
        ci = IAMRole("CI role:\nmain branch, ECR push")
        dp = IAMRole("Deploy role:\nenvironment, ECS update")
        oidc = IAM("GitHub OIDC\nprovider")
        kms = KMS("Key strategy\n(aws-managed or CMK)")
    net >> alb >> sg >> ep
    oidc >> ci
    oidc >> dp
    kms - Edge(style="dotted") - sg

with d("disaster-recovery-diagram", "Disaster recovery: rebuild in Ireland from the same code"):
    with Cluster("af-south-1 (primary)", graph_attr=NEW):
        prim = Fargate("Services")
        img = ECR("Shared ECR images")
    with Cluster("eu-west-1 (DR)", graph_attr=DR):
        dr = Fargate("Same stack,\nzero tasks until failover")
        dimg = ECR("Images pushed on\nfailover")
    dns = Route53("Landing Zone\nhosted zone")
    dns >> Edge(label="serves") >> prim
    dns >> Edge(label="record switch", style="dashed", color="#2E7D32") >> dr
    img >> Edge(label="re-run the pipeline\nagainst eu-west-1", style="dashed") >> dimg

with d("regional-placement", "Regional placement"):
    with Cluster("af-south-1 - primary (all platform services available)", graph_attr=NEW):
        a = ECS("ECS and Fargate")
        b = ELB("Application Load\nBalancer")
        c = Cloudwatch("CloudWatch")
        e = ECR("ECR")
    with Cluster("us-east-1 - Landing Zone logging and CloudFront certificate", graph_attr=LZ):
        l = S3("Log buckets")
    with Cluster("eu-west-1 - DR and Ireland rule fallback", graph_attr=DR):
        dr = Fargate("Stack on demand")
    a - b
    a - c
    a - e
    c - Edge(style="dotted") - l

with d("network-architecture", "Network architecture"):
    net = Users("Internet")
    with Cluster("Landing Zone VPC 10.10.0.0/16 (consumed)", graph_attr=LZ):
        with Cluster("Public subnets", graph_attr=NEW):
            alb = ELB("ALB")
        with Cluster("Private subnets", graph_attr=NEW):
            f = Fargate("Fargate tasks")
        with Cluster("Endpoints (only if missing)", graph_attr=NEW):
            ep = Endpoint("ECR api, ECR dkr,\nLogs, S3 gateway")
    net >> alb >> f >> ep
