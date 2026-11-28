from django.core.management.base import BaseCommand
from games.models import Challenge


CHALLENGES = [
    ("The Confident Lecturer", "Your lecturer says, “This topic is very simple,” then fills the entire board with equations.", "scenario", "easy", 15),
    ("Group Work Legend", "A group member appears on presentation day and asks, “So, what exactly are we presenting?”", "campus", "easy", 15),
    ("The Boda Negotiation", "You ask for a boda fare. The rider looks at you and says, “Boss, even fuel knows the price has changed.”", "scenario", "medium", 15),
    ("Silent Library", "Someone's stomach makes a sound so loud that three people turn around and one person whispers, “Amen.”", "scenario", "medium", 15),
    ("The Missing Notes", "Your friend says they have the notes, but the only file they send is named FINAL_NOTES_REAL_FINAL_2.pdf.", "campus", "easy", 15),
    ("The Riddle", "What has many keys but cannot open a single door?", "riddle", "medium", 15),
    ("The Exam Exit", "The first student leaves the exam hall after ten minutes. Everyone else suddenly starts questioning their entire education.", "scenario", "hard", 15),
    ("The One-Liner", "My bank account and I are in a long-distance relationship. We rarely see each other.", "one_liner", "easy", 15),
    ("Attendance Check", "The lecturer asks, “Is Emmanuel here?” and five different people answer, “He went to print something.”", "campus", "medium", 15),
    ("The Group Chat", "The group chat has 147 messages. You open it and the latest message says, “Guys, please read from the beginning.”", "campus", "hard", 15),
]


class Command(BaseCommand):
    help = "Load the starter Don't Laugh challenge deck."

    def handle(self, *args, **options):
        created = 0
        for index, (title, prompt, category, difficulty, seconds) in enumerate(CHALLENGES, start=1):
            _, was_created = Challenge.objects.update_or_create(
                title=title,
                defaults={
                    "prompt": prompt,
                    "category": category,
                    "difficulty": difficulty,
                    "time_limit_seconds": seconds,
                    "is_active": True,
                    "sort_order": index,
                },
            )
            created += int(was_created)
        self.stdout.write(self.style.SUCCESS(
            f"Challenge deck ready: {len(CHALLENGES)} prompts ({created} newly created)."
        ))
