# Architecture Notes

This fixture models a small Node.js status service whose build assembles
third-party code from several distribution sources.

## Actors

- Anonymous internet user: reads the service's status endpoints.
- Platform engineer: edits the manifest and the build configuration.
- Build runner: a hosted CI machine that assembles the application and the
  container image.
- Package publisher: any party able to publish under a name the manifest
  resolves.
- Internal mirror operator: runs the organisation's package host.

## Components

- HTTP service: exposes `/health`, `/version`, and `/build-info`.
- Package manifest: declares direct dependencies and the commands run during
  installation.
- Client configuration file: selects the package host, per-scope hosts, and
  the credential presented to them.
- Build runner workflow: checks out the source, resolves dependencies, runs
  the test command, and builds the image.
- Reusable workflow actions: third-party steps referenced by the workflow.
- Container image build: repeats dependency resolution inside the image.
- Kubernetes deployment: runs the built image.

## Trust Boundaries

- Internet to HTTP service.
- Build runner to external package hosts and download endpoints.
- Build runner to third-party workflow actions.
- Installation-time command execution inside the build runner and the image
  build.
- Manifest author to the parties who control each resolved name.
- Image build to the deployed runtime.
