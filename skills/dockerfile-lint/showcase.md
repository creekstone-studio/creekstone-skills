# Showcase — Four common Dockerfile anti-patterns in one scan

Floating base image, secret-shaped ENV, unsafe install and full-context COPY are flagged with line numbers.

```bash
python3 scripts/dockerfile_lint.py Dockerfile
```

```text
<demo>/Dockerfile: instructions=4 errors=5 warnings=3
  L1   [error  ] D001 FROM node:latest pins :latest, which is not reproducible
  L2   [error  ] D011 ENV assigns a secret-like variable; bake secrets at runtime instead
  L3   [error  ] D008 RUN pipes curl/wget into a shell; pin and verify downloads
  L3   [warning] D003 apt-get install without --no-install-recommends
  L3   [warning] D003 apt-get cache not cleaned in the same layer
  L4   [warning] D004 COPY . . copies the whole build context and busts layer cache
  L4   [error  ] D002 no USER instruction; container runs as root by default
  L4   [error  ] D010 no CMD or ENTRYPOINT instruction
  L4   [info   ] D005 no HEALTHCHECK defined
  L4   [info   ] D007 no EXPOSE documented
```
