from morphcloud.api import MorphCloudClient

client = MorphCloudClient()

# List available base images
print("Available base images:")
images = client.images.list()
for image in images:
    print(f"  {image.id}:\t{image.name}")

# Create a snapshot from a base image
print("\nCreating snapshot...", end="", flush=True)
snapshot = client.snapshots.create(
    image_id="morphvm-minimal",
    vcpus=1,
    memory=512,
    disk_size=1024,
)
print("done")

# Start an instance
print("Starting instance...", end="", flush=True)
instance = client.instances.start(snapshot_id=snapshot.id)
instance.wait_until_ready()
print("done")

# Run a command via SSH
with instance.ssh() as ssh:
    result = ssh.run("echo 'Hello from Morph Cloud!'")
    print(f"\nRemote says: {result.stdout}")

# Clean up
print("Stopping instance...", end="", flush=True)
instance.stop()
print("done")
