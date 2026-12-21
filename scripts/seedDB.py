import asyncio
import random
from datetime import datetime, timedelta, timezone
from sqlalchemy import select

from app.db import AsyncSessionLocal
from app.models import Incident, ServiceRequest, User

INCIDENT_TEMPLATES = [
    ("Production Subscription Contributor Access Failing", "P1"),
    ("AskPHD Portal Timeout During Vendor Onboarding (504)", "P2"),
    ("SonarQube Scan Failing on ServicesCode Repo (OOM)", "P2"),
    ("Lost Corporate Laptop Reported During Travel", "P1"),
    ("AKS Cluster Pod CrashLoopBackOff in West Europe", "P1"),
    ("VPN Gateway Error 809 on Corporate Windows 11", "P2"),
    ("ADO Build Agent Pool Exhausted During Release", "P2"),
    ("Entra ID Conditional Access Blocking BPO Sign-In", "P1"),
    ("Postgres Read Replica Replication Lag > 30s", "P2"),
    ("Internal NuGet Feed Returning 403 Forbidden", "P3"),
]

SR_TEMPLATES = [
    ("New ADO Build Pipeline for Payment Microservice", "Services DevOps"),
    ("ISD Service Tree Onboarding for Core API", "Engineering Fundamentals"),
    ("Replacement MacBook Pro 16-inch Issuance", "Services Asset"),
    ("Production Azure Subscription Quota Increase", "Azure Subscriptions"),
    ("Vendor GRM Portal Onboarding & Access Setup", "Partner Delivery Operations"),
    ("GitHub Copilot Enterprise Seat Provisioning", "Engineering Fundamentals"),
    ("Key Vault Secret Rotation Automation Setup", "Services DevOps"),
    ("New Dev Environment VM Provisioning (Standard_D4s)", "Azure Subscriptions"),
]


async def seed_database() -> None:
    async with AsyncSessionLocal() as session:
        existing = await session.scalar(select(User.id).limit(1))
        if existing is not None:
            print("Database already seeded. Skipping.")
            return

        users = [
            # Requesters
            User(name="Parth Prabhune", email="parth@company.com", department="Engineering", role="requester"),
            User(name="Sneha Kulkarni", email="sneha.k@company.com", department="Finance", role="requester"),
            User(name="Vikram Joshi", email="vikram.j@company.com", department="Partner Ops", role="requester"),
            User(name="Meera Iyer", email="meera.i@company.com", department="Product", role="requester"),
            # Fulfillers
            User(name="Aarav Sharma", email="aarav.devops@company.com", department="IT Ops", role="fulfiller", team="Services DevOps"),
            User(name="Priya Nair", email="priya.azure@company.com", department="Cloud Infra", role="fulfiller", team="Azure Subscriptions"),
            User(name="Rohan Verma", email="rohan.asset@company.com", department="Workplace IT", role="fulfiller", team="Services Asset"),
            User(name="Ananya Rao", email="ananya.eng@company.com", department="Platform", role="fulfiller", team="Engineering Fundamentals"),
            User(name="Kabir Mehta", email="kabir.ops@company.com", department="Partner Ops", role="fulfiller", team="Partner Delivery Operations"),
            User(name="Neha Gupta", email="neha.cloud@company.com", department="Cloud Infra", role="fulfiller", team="Azure Subscriptions"),
        ]
        session.add_all(users)
        await session.flush()

        requesters = [u for u in users if u.role == "requester"]
        fulfillers = [u for u in users if u.role == "fulfiller"]
        now = datetime.now(timezone.utc)

        incidents: list[Incident] = []
        for idx in range(1, 36):
            title, priority = random.choice(INCIDENT_TEMPLATES)
            status = random.choice(["open", "in_progress", "resolved", "closed"])
            created_at = now - timedelta(days=random.randint(0, 60), hours=random.randint(0, 23))
            resolved_at = (
                created_at + timedelta(hours=random.randint(1, 72))
                if status in ("resolved", "closed")
                else None
            )
            # ~15% unassigned to test "unassigned tickets" queries
            assignee = None if random.random() < 0.15 else random.choice(fulfillers)
            sla_breached = (priority == "P1" and random.random() < 0.45) or random.random() < 0.15

            incidents.append(
                Incident(
                    ticket_number=f"INC-{1000 + idx}",
                    title=title,
                    priority=priority,
                    status=status,
                    sla_breached=sla_breached,
                    requester_id=random.choice(requesters).id,
                    assigned_to_id=assignee.id if assignee else None,
                    created_at=created_at,
                    resolved_at=resolved_at,
                )
            )

        service_requests: list[ServiceRequest] = []
        for idx in range(1, 36):
            title, catalog_item = random.choice(SR_TEMPLATES)
            approval_status = random.choices(["pending", "approved", "rejected"], weights=[0.25, 0.65, 0.10])[0]
            if approval_status == "rejected":
                status = "open"
            else:
                status = random.choice(["open", "in_progress", "fulfilled"])

            created_at = now - timedelta(days=random.randint(0, 60), hours=random.randint(0, 23))
            fulfilled_at = (
                created_at + timedelta(hours=random.randint(4, 96))
                if status == "fulfilled"
                else None
            )
            assignee = None if random.random() < 0.15 else random.choice(fulfillers)

            service_requests.append(
                ServiceRequest(
                    ticket_number=f"SR-{2000 + idx}",
                    title=title,
                    catalog_item=catalog_item,
                    approval_status=approval_status,
                    status=status,
                    requester_id=random.choice(requesters).id,
                    assigned_to_id=assignee.id if assignee else None,
                    created_at=created_at,
                    fulfilled_at=fulfilled_at,
                )
            )

        session.add_all(incidents + service_requests)
        await session.commit()
        print(f"Seeded {len(users)} users, {len(incidents)} incidents, {len(service_requests)} service requests.")


if __name__ == "__main__":
    asyncio.run(seed_database())