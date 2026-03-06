from morphcloud.api import MorphCloudClient

client = MorphCloudClient()

# Create a base snapshot
print("Creating base snapshot...", flush=True)
base = client.snapshots.create(
    image_id="morphvm-minimal",
    vcpus=1,
    memory=512,
    disk_size=1024,
)

# Install Python on the base — this becomes our common ancestor
print("Installing Python (common ancestor)...", flush=True)
python_snap = base.exec("apt-get update -qq && apt-get install -y -qq python3 python3-pip > /dev/null 2>&1")

# Branch A: data science path
print("Branch A: installing numpy...", flush=True)
branch_a = python_snap.exec("pip install --break-system-packages -q numpy 2>/dev/null")

# Branch B: web server path (diverges from same ancestor)
print("Branch B: installing flask...", flush=True)
branch_b = python_snap.exec("pip install --break-system-packages -q flask 2>/dev/null")

# Start instances from both branches
print("Starting instances from both branches...", flush=True)
inst_a = client.instances.start(snapshot_id=branch_a.id)
inst_b = client.instances.start(snapshot_id=branch_b.id)
inst_a.wait_until_ready()
inst_b.wait_until_ready()

# Show that each branch has different packages installed
with inst_a.ssh() as ssh:
    result = ssh.run("python3 -c \"import numpy; print(f'numpy {numpy.__version__}')\"")
    print(f"\nBranch A has: {result.stdout.strip()}")
    result = ssh.run("python3 -c \"import flask\" 2>&1 || echo 'no flask'")
    print(f"Branch A:     {result.stdout.strip()}")

with inst_b.ssh() as ssh:
    result = ssh.run("python3 -c \"import flask; print(f'flask {flask.__version__}')\"")
    print(f"\nBranch B has: {result.stdout.strip()}")
    result = ssh.run("python3 -c \"import numpy\" 2>&1 || echo 'no numpy'")
    print(f"Branch B:     {result.stdout.strip()}")

# Clean up
print("\nStopping instances...", end="", flush=True)
inst_a.stop()
inst_b.stop()
print("done")
