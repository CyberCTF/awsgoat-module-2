# Upstream

| | |
| --- | --- |
| Project | AWSGoat |
| Repository | https://github.com/ine-labs/AWSGoat |
| Version | master (no releases) |
| Commit | 0ca9678211403d94bf42b53c6d575f2c59c89270 (2026-11-04) |
| Licence | MIT |

That commit, without its Git history, split in two:

- `cloud/` is its `modules/module-2/` (the Terraform root module this lab applies, as upstream's
  GitHub Actions workflow does), with the launcher's `cloud/lab.yml` added and one change to
  `cloud/main.tf`: the database's address goes into the task definition by `replace()` instead
  of a deploy step rewriting the file during the apply, and the `template_file` reads are
  `file()` (README.md, "The change to upstream");
- `app/` is everything else but `modules/` (README, licence, attack and defence manuals,
  `policy/`, upstream's workflows). Module 1 is the `awsgoat-module-1` lab.

To update: replace both from a newer commit the same way, apply the change again, and change
this table.

Changes since the previous commit (b24869ad, 2025-05-20): the container instance is a t3.micro
instead of a t2.micro (no longer Free Tier eligible); the application's pages got layout fixes in
`src/`. The lab runs upstream's published image (`public.ecr.aws/p3q0v3y2/aws-goat-m2:latest`),
not `src/`: those fixes reach it only when INE publishes the image again.
