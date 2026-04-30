# dev environment

Smallest viable footprint: db.t4g.small, single-AZ, no DR, retention 7d.
Tear down nightly via the `cost-control` module's EventBridge rule
(activated when applied for real).

```bash
make infra-plan ENV=dev
```
