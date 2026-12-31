import asyncio
import time

import httpx
from sqlalchemy.orm import Session

from database import Check, Site, engine

MAX_CONCURRENT_CHECKS = 10 


async def check_one_site(
    client: httpx.AsyncClient,
    site_id: int,
    url: str,
    semaphore: asyncio.Semaphore,
) -> Check:
    async with semaphore:
        started_at = time.perf_counter()

        try:
            response = await client.get(url)
            response_time_ms = round((time.perf_counter() - started_at) * 1000)
            status = "up" if response.status_code < 400 else "down"

            return Check(
                site_id=site_id,
                status=status,
                status_code=response.status_code,
                response_time_ms=response_time_ms,
            )
        except (httpx.RequestError, httpx.InvalidURL):
            return Check(
                site_id=site_id,
                status="down",
                status_code=None,
                response_time_ms=None,
            )


async def check_all_sites() -> None:
    with Session(engine) as session:
        sites = session.query(Site.id, Site.url).all()

    if not sites:
        return 

    semaphore = asyncio.Semaphore(MAX_CONCURRENT_CHECKS)

    async with httpx.AsyncClient(follow_redirects=True, timeout=5) as client:
        checks = await asyncio.gather(
            *(
                check_one_site(client, site_id, url, semaphore)
                for site_id, url in sites
            )
        )

    with Session(engine) as session:
        session.add_all(checks)
        session.commit()