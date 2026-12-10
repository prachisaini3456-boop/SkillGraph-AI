

from backend.visualization import (
    generate_language_chart,
    generate_top_repositories_chart
)

print("\nGenerating Language Distribution Chart...")

languages = generate_language_chart()

print(languages)


print("\nGenerating Top Repositories Chart...")

repositories = generate_top_repositories_chart()

for repo in repositories:
    print(repo)


print("\nAll charts generated successfully!")
