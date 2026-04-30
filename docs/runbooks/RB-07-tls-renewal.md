# RB-07 — TLS certificate near expiry

ACM auto-renews. If this fires, DNS validation is broken. Check Route53
records. Manually rotate via ACM console; update CloudFront / ALB.
