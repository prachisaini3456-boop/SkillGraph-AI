
# Technology Ecosystem Dataset

TECHNOLOGY_ECOSYSTEM = {

    "Python": [
        "Django",
        "Flask",
        "FastAPI",
        "TensorFlow",
        "PyTorch",
        "Scikit-learn"
    ],

    "JavaScript": [
        "React",
        "Node.js",
        "Express.js",
        "Vue.js",
        "Angular"
    ],

    "TypeScript": [
        "Angular",
        "React",
        "Next.js",
        "NestJS"
    ],

    "Java": [
        "Spring Boot",
        "Hibernate",
        "Maven",
        "Gradle"
    ],

    "C++": [
        "Qt",
        "Boost",
        "Unreal Engine"
    ],

    "PHP": [
        "Laravel",
        "Symfony",
        "WordPress"
    ],

    "Ruby": [
        "Ruby on Rails",
        "Sinatra"
    ]
}


def get_related_technologies(language):

    language = language.strip().lower()

    technologies = {
        key.lower(): value
        for key, value in TECHNOLOGY_ECOSYSTEM.items()
    }

    related = technologies.get(language, [])

    return {
        "language": language,
        "related_technologies": related,
        "total_related_technologies": len(related)
    }


def build_technology_graph():

    nodes = []
    edges = []
    added_nodes = set()

    for language, technologies in TECHNOLOGY_ECOSYSTEM.items():

        language_id = language.lower().replace(" ", "-")

        # Add language node only once
        if language_id not in added_nodes:
            nodes.append({
                "id": language_id,
                "label": language,
                "type": "programming_language",
                "description": f"{language} programming language"
            })
            added_nodes.add(language_id)

        for technology in technologies:

            technology_id = technology.lower().replace(
                " ", "-"
            ).replace(".", "-")

            # Avoid duplicate technology nodes
            if technology_id not in added_nodes:
                nodes.append({
                    "id": technology_id,
                    "label": technology,
                    "type": "framework_or_tool",
                    "description": f"{technology} technology"
                })
                added_nodes.add(technology_id)

            edges.append({
                "source": language_id,
                "target": technology_id,
                "relationship": "ecosystem_of"
            })

    return {
        "graph_name": "SkillGraph AI Technology Ecosystem",
        "total_nodes": len(nodes),
        "total_connections": len(edges),
        "nodes": nodes,
        "edges": edges
    }
