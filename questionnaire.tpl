<!-- AVrateVoyager questionnaire template: templates/questionnaire.tpl -->
<!-- Participant background questions for the Instagram filter study -->

<script>
questions = [
    {
        'type': 'choice',
        'question': 'What is your age?',
        'qkey': 'user_age_range',
        'options': ['', '< 18', '18 to 24', '25 to 29', '30 to 39', '40 to 49', '50+']
    },
    {
        'type': 'choice',
        'question': 'What is your gender?',
        'qkey': 'user_gender',
        'options': ['', 'Male', 'Female', 'Non-binary / third gender', 'Prefer not to say']
    },
    {
        'type': 'choice',
        'question': 'How often do you use Instagram or similar photo-sharing platforms?',
        'qkey': 'insta_frequency',
        'options': ['', 'Daily', 'Several times a week', 'Once a week', 'Rarely', 'Never']
    },
    {
        'type': 'choice',
        'question': 'Do you have experience with photo editing or photography?',
        'qkey': 'photo_experience',
        'options': ['', 'None', 'Casual (basic editing)', 'Intermediate', 'Professional / semi-professional']
    },
    {
        'type': 'choice',
        'question': 'Do you wear glasses or contact lenses and are currently wearing them?',
        'qkey': 'vision_correction',
        'options': ['', 'No correction needed', 'Yes, I am wearing correction now', 'I have correction but am not wearing it']
    },
    {
        'type': 'choice',
        'question': 'What type of display are you using for this test?',
        'qkey': 'display_type',
        'options': ['', 'Laptop screen', 'Desktop monitor', 'Tablet', 'Smartphone', 'TV / large screen']
    }
]
</script>
