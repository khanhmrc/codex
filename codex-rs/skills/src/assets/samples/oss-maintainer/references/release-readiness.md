# Release readiness checklist

Use this as a review aid, not as authorization to publish. Adapt it to the repository's release
policy and requested version.

- [ ] Confirm the exact release range and target version with the maintainer.
- [ ] Summarize user-visible changes and link to their source commits or pull requests.
- [ ] Confirm required tests and CI checks have completed; list anything not verified.
- [ ] Check whether user-facing docs, migration notes, or compatibility notes need updates.
- [ ] Review dependency, security, and platform-specific changes for release-note impact.
- [ ] Verify package names, artifacts, and supported platforms against the project's existing
      release process.
- [ ] Confirm known limitations and unresolved regressions are disclosed.
- [ ] Prepare draft notes for maintainer approval.

Do not create tags, publish artifacts, edit release metadata, or announce a release unless the
user explicitly requests that action.
