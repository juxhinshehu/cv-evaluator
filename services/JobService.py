class JobService:

    def __init__(self, batch_size=5):
        self.batch_size = batch_size

        # In a real life scenario we would get this data from a database
        self.job_requirements = [
                "Develop backend applications using Python",
                "Build and maintain REST APIs",
                "Work with web frameworks like Flask, Django, or FastAPI",
                "Design scalable and maintainable software systems",
                "Write clean and efficient code",
                "Debug and troubleshoot software issues",
                "Collaborate with cross-functional teams",
                "Use Git for version control",
                "Work with SQL or NoSQL databases",
                "Understand microservices architecture",
                "Integrate external APIs and services",
                "Optimize application performance",
                "Work with cloud platforms like AWS or GCP",
                "Use Docker for containerization",
                "Understand CI/CD pipelines",
                "Apply software design patterns",
                "Write reusable and testable code",
                "Handle data processing tasks",
                "Have basic understanding of AI or machine learning concepts"
        ]

    def get_job_requirement_batches(self):
        return [
            self.job_requirements[i:i + self.batch_size]
            for i in range(0, len(self.job_requirements), self.batch_size)
        ]

    def get_job_requirements(self):
        return self.job_requirements