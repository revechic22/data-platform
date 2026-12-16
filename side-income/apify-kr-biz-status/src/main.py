import os
import httpx
from apify import Actor
from .logic import normalize, checksum_ok, map_record, invalid_record, chunks

API = "https://api.odcloud.kr/api/nts-businessman/v1/status"
EVENT = "business-checked"


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        raw = list(inp.get("businessNumbers") or [])
        skip_invalid = inp.get("skipInvalid", True)
        key = os.environ.get("NTS_SERVICE_KEY")
        if not key:
            await Actor.fail(status_message="Service key is not configured.")
            return
        if not raw:
            await Actor.fail(status_message="Provide at least one business number in 'businessNumbers'.")
            return

        # de-duplicate while keeping first original input for each number
        seen, valid, invalid = {}, [], []
        for item in raw:
            d = normalize(item)
            if d in seen:
                continue
            seen[d] = item
            (valid if checksum_ok(d) else invalid).append(d)

        Actor.log.info(f"{len(seen)} unique numbers: {len(valid)} valid, {len(invalid)} failed checksum")
        if not skip_invalid:
            await Actor.push_data([invalid_record(seen[d], d) for d in invalid])

        async with httpx.AsyncClient(timeout=30) as client:
            for batch in chunks(valid, 100):
                r = await client.post(API, params={"serviceKey": key, "returnType": "JSON"},
                                      json={"b_no": batch})
                if r.status_code != 200:
                    Actor.log.error(f"NTS API HTTP {r.status_code}: {r.text[:200]}")
                    await Actor.fail(status_message=f"Upstream NTS API error ({r.status_code}). You were not charged for unfinished numbers.")
                    return
                try:
                    rows = r.json().get("data") or []
                except ValueError:
                    Actor.log.error(f"NTS API returned a non-JSON body: {r.text[:200]}")
                    await Actor.fail(status_message="Upstream NTS API returned an unexpected response. You were not charged for unfinished numbers.")
                    return
                records = [map_record(x, seen.get(x.get("b_no"), x.get("b_no"))) for x in rows]
                res = await Actor.charge(EVENT, count=len(records))
                await Actor.push_data(records[:res.charged_count] if res.event_charge_limit_reached else records)
                if res.event_charge_limit_reached:
                    Actor.log.warning("Max charge limit reached; stopping.")
                    break
