# RB-09 — Frontend / API deploy fails health check

ECS deploy stuck on new task version. Check new task CloudWatch logs +
ECS event log. Roll back by re-deploying previous Git tag if the new
image is bad. Why didn't CI catch it? File a test gap.
