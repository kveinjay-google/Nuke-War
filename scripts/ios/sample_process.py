#!/usr/bin/env python3
"""Bounded DVT process samples: PID+birth identity, explicit missing rows.

Run with the existing pymobiledevice3 virtualenv. Do not patch its installed
CLI: that CLI treats a single absent optional uniqueID as process exit.
"""
import math


class Selection:
    def __init__(self, pid):
        if type(pid) is not int or pid <= 0:
            raise ValueError('Positive PID required')
        self.pid, self.start = pid, None

    def sample(self, snapshot, timestamp):
        matches=[p for p in snapshot if p.get('pid')==self.pid]
        if len(matches)>1:
            raise ValueError('Ambiguous selected PID')
        if not matches:
            return dict(kind='missing',pid=self.pid,startAbsTime=self.start,timestamp=timestamp)
        row=dict(matches[0])
        birth=row.get('startAbsTime')
        if type(birth) is not int or birth < 0 or (self.start is not None and birth!=self.start):
            raise ValueError('Process birth changed or unavailable')
        self.start=birth
        return dict(row,kind='sample',timestamp=timestamp)


def main():
    import asyncio
    from datetime import datetime, timezone
    import json
    from pathlib import Path
    from pymobiledevice3.cli.cli_common import ServiceProviderDep, async_command, default_json_encoder
    from pymobiledevice3.services.dvt.instruments.dvt_provider import DvtProvider
    from pymobiledevice3.services.dvt.instruments.sysmontap import Sysmontap
    from typer_injector import InjectingTyper

    cli=InjectingTyper()

    @cli.command()
    @async_command
    async def capture(service_provider: ServiceProviderDep,pid:int,seconds:float,output:Path):
        if not math.isfinite(seconds) or not 5 <= seconds <= 1200:
            raise ValueError('Choose 5..1200 seconds')
        selected=Selection(pid)
        loop=asyncio.get_running_loop()
        # External collector bounds connection setup too. Never keep retrying a
        # missing process, or manufacture a zero-CPU row for it.
        async with DvtProvider(service_provider) as dvt, await Sysmontap.create(dvt,interval=1000) as sysmon:
            deadline=None
            first=True
            with output.open('x') as stream:
                async for snapshot in sysmon.iter_processes():
                    if first:
                        first=False
                        continue  # initial Sysmontap sample has no interval CPU
                    if deadline is None:
                        deadline=loop.time()+seconds
                    if loop.time()>=deadline:
                        break
                    row=selected.sample(snapshot,datetime.now(timezone.utc).isoformat())
                    stream.write(json.dumps(row,default=default_json_encoder,allow_nan=False)+'\n')
                    stream.flush()
    cli()


if __name__=='__main__':
    main()
