# AWSGoat: module 2

[AWSGoat](https://github.com/ine-labs/AWSGoat) by INE: a damn vulnerable AWS infrastructure. This
repository runs its module 2 in your own AWS account: [`cloud/`](cloud) is AWSGoat's Terraform
module for it, with one change (below), and the Cyber CTF launcher's lab file
[`cloud/lab.yml`](cloud/lab.yml) beside it. The rest of AWSGoat (its attack and defence manuals,
policy and licence) sits unchanged in [`app/`](app).

| Cloud services | What |
| --- | --- |
| ELB, ECS on EC2 | The payroll application (container `public.ecr.aws/p3q0v3y2/aws-goat-m2`) on a t3.micro container instance, behind an Application Load Balancer |
| RDS | A db.t3.micro MySQL 8.0 database, its credentials in Secrets Manager |
| IAM, VPC | Instance and task roles with privilege escalation paths; the network |

It always runs in `us-east-1` (upstream's provider sets the region), whatever the account's
default region.

## Cost

About **$0.28 an hour** while it runs:

| | An hour |
| --- | --- |
| RDS MySQL 8.0 Extended Support: 8.0 left standard support on 2026-07-31, so a new 8.0 database is billed $0.10 per vCPU-hour, 2 vCPUs | $0.20 |
| Application Load Balancer, at least one capacity unit | $0.03 |
| db.t3.micro database and its storage | $0.02 |
| t3.micro container instance and its disk | $0.015 |
| Three public IPv4 addresses (the load balancer's two, the instance's) | $0.015 |

Upstream pins MySQL 8.0; moving the database to 8.4 would remove the Extended Support charge,
once the application is checked against it.

## Run it

From the Cyber CTF launcher: start it on an AWS account; Stop (or the account's auto-stop)
destroys it.

By hand, with Terraform and the AWS CLI signed in to an account you use for nothing else (the
module needs nothing else on this machine):

```bash
terraform -chdir=cloud init
terraform -chdir=cloud apply      # about 6 minutes (the database); prints ad_Target_URL
terraform -chdir=cloud destroy
```

The application answers at `http://<ad_Target_URL>` a minute or two after the apply, once its
container has started.

### The change to upstream

Upstream's deploy step wrote the database's address into `resources/ecs/task_definition.json`
during the apply (and put the placeholder back after), which current Terraform refuses on the
first apply (`function returned an inconsistent result`; upstream's own workflow pins Terraform
1.10.5). `cloud/main.tf` puts the address into the task definition directly
(`replace(file(...), "RDS_ENDPOINT_VALUE", <database address>)`), so one apply creates
everything and nothing is written into `cloud/`. The two `template_file` reads become `file()`
(neither file has a template expression): the deprecated `template` and `null` providers, and
bash and sed on this machine, are no longer needed.

## Cleanup

A destroy (the launcher's Stop) removes everything Terraform created, the database without a
final snapshot and the Secrets Manager secret without a recovery window. What AWS keeps
afterwards costs nothing:

- the deregistered task definition revision (`ECS-Lab-Task-definition:N`, INACTIVE):
  `aws ecs delete-task-definitions --region us-east-1 --task-definitions ECS-Lab-Task-definition:N`
  removes it;
- the service-linked roles AWS creates on first use (ECS, Auto Scaling, Elastic Load Balancing,
  RDS).

Lab guide: [`app/attack-manuals/module-2/`](app/attack-manuals/module-2).

Upstream version and commit: [UPSTREAM.md](UPSTREAM.md).

## Licence

MIT, as AWSGoat ([LICENSE](LICENSE), [app/LICENSE](app/LICENSE)). This lab is deliberately
vulnerable: deploy it only in an account you use for nothing else, and destroy it when you are
done.
