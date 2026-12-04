# endoflife.date — release data for `make toolchains`

Observed 2026-12-04.

- `GET https://endoflife.date/api/v1/products/<product>`: `result.releases[]`, newest first,
  with `name` (the cycle), `releaseDate`, `isLts`, `ltsFrom`, `eolFrom` and `latest.name`.
  An LTS cycle can be listed with `isLts: true` before `ltsFrom` arrives.
- Cloud sessions under the default network policy are refused `endoflife.date` (proxy 403)
  but reach `raw.githubusercontent.com`, where
  `endoflife-date/endoflife.date/master/products/<product>.md` holds the same data as YAML
  front matter (`releaseCycle`, `releaseDate`, `lts` as a date or boolean, `eol`, `latest`);
  it was updated the same week as the API.
- Not covered there: TypeScript, Swift, Dart, Zig, R, Haskell (`ghc` is). TypeScript is read
  from `https://registry.npmjs.org/typescript/latest`.
