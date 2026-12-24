import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 7 — Speaking at work I: projects, tasks, instructions, customer questions, meeting recaps. */
export const EN_WEEK_07: Lesson[] = [
  {
    ...META,
    id: 'en-w07-l1',
    week: 7,
    order: 31,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Talking about a property project',
    objective: 'Describe a real-estate project, its audience and its main selling point clearly.',
    minutes: 13,
    prerequisites: ['en-w06-l5'],
    explanation:
      "In marketing meetings, you often need to describe a project in under a minute. Cover four things: what it is, who it is for, what makes it different, and how you plan to present it. Specific facts and precise adjectives work better than general praise. Keep claims honest — no 'best in the world'.",
    vocab: [
      {
        id: 'en-w07-l1-p1',
        target: "It's aimed at …",
        meaning: 'Names the target audience.',
        example: { target: "It's aimed at young professionals who work in the city centre.", meaning: 'Target audience.' },
      },
      {
        id: 'en-w07-l1-p2',
        target: 'The project offers …',
        meaning: 'Introduces the main features.',
        example: { target: 'The project offers one- and two-bedroom apartments with shared workspaces.', meaning: 'Features.' },
      },
      {
        id: 'en-w07-l1-p3',
        target: 'What sets it apart is …',
        meaning: 'States the unique selling point.',
        example: { target: 'What sets it apart is the rooftop garden with a view of the old town.', meaning: 'Unique selling point.' },
      },
      {
        id: 'en-w07-l1-p4',
        target: 'We plan to position it as …',
        meaning: 'Explains how you want people to see the project.',
        example: { target: 'We plan to position it as calm city living for remote workers.', meaning: 'Positioning.' },
      },
      {
        id: 'en-w07-l1-p5',
        target: 'the target audience',
        meaning: 'The specific group of people the marketing is for.',
        example: { target: 'Our target audience is first-time buyers aged 25 to 35.', meaning: 'Key marketing term.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w07-l1-q1',
        prompt: 'Which sentence states a unique selling point?',
        options: ['The building has walls and windows.', 'What sets it apart is that every unit has a private garden.', 'It is a building in a city.'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w07-l1-q2',
        prompt: 'Complete: "It\'s ___ at retired couples who want a quiet coastal life."',
        answers: ['aimed', 'targeted'],
      },
      {
        kind: 'match',
        id: 'en-w07-l1-q3',
        prompt: 'Match each phrase to what it describes.',
        pairs: [
          { left: "It's aimed at …", right: 'Who it is for' },
          { left: 'The project offers …', right: 'What it includes' },
          { left: 'What sets it apart is …', right: 'What makes it different' },
          { left: 'We plan to position it as …', right: 'How we want people to see it' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w07-l1-q4',
        prompt: 'Describe a real or imagined property project in four sentences using the four phrases above.',
        modelAnswer: "The project offers twenty townhouses with small private gardens. It's aimed at young families who want more space outside the city. What sets it apart is the walking path to a nearby lake. We plan to position it as a weekend feeling, every day of the week.",
      },
    ],
    speaking: {
      prompt: 'Present a property project (real or imagined) to your team in 75–90 seconds: what it is, who it is for, what sets it apart and how you plan to position it.',
      seconds: 90,
    },
    writing: 'Write a one-paragraph project brief (4–5 sentences) you could share with a designer.',
    realLife: 'For the next project you work on, write one sentence starting "What sets it apart is…".',
    reviewIds: ['en-w03-l3-p2', 'en-w03-l5-p1', 'en-w06-l1-p1'],
    english: {
      examples: [
        { weak: 'It is for everybody, all people.', better: "It's aimed at first-time buyers with a modest budget.", note: 'A specific audience is easier to market to.' },
        { weak: 'It is the best project in the whole world.', better: 'What sets it apart is the large shared garden.', note: 'Honest, specific advantages build trust.' },
        { weak: 'There are flats and things and a gym and stuff.', better: 'The project offers studio and one-bedroom flats, a gym and secure parking.', note: 'Complete, precise list.' },
      ],
      readAloud:
        "The project offers sixty apartments / close to the business district. / It's aimed at young professionals. / What sets it apart / is the shared rooftop workspace. / We plan to position it / as a home that works as hard as you do.",
      rewrite: {
        original: 'So the project is, like, apartments, nice ones, for, you know, people, young people maybe, and there is a roof thing, a garden, and it is good.',
        sample: 'The project offers modern apartments for young professionals. Its main feature is a rooftop garden.',
      },
    },
  },
  {
    ...META,
    id: 'en-w07-l2',
    week: 7,
    order: 32,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Explaining a task to a colleague',
    objective: 'Delegate or explain a task with a clear goal, details and deadline.',
    minutes: 13,
    prerequisites: ['en-w07-l1'],
    explanation:
      "When you hand over a task, the other person needs four things: what to do, why it matters, when it is due, and where to find what they need. Say the goal first, then the details. End by inviting questions — this saves time later. A polite request form ('Could you…?') keeps the tone friendly.",
    vocab: [
      {
        id: 'en-w07-l2-p1',
        target: 'Could you take care of …?',
        meaning: 'A polite way to give someone a task.',
        example: { target: 'Could you take care of the captions for this week\'s videos?', meaning: 'Delegating.' },
      },
      {
        id: 'en-w07-l2-p2',
        target: 'The goal is to …',
        meaning: 'Explains why the task matters.',
        example: { target: 'The goal is to have every video ready before the launch.', meaning: 'Purpose.' },
      },
      {
        id: 'en-w07-l2-p3',
        target: 'What I need from you is …',
        meaning: 'Clarifies the exact output you expect.',
        example: { target: 'What I need from you is three caption options per video.', meaning: 'Expected output.' },
      },
      {
        id: 'en-w07-l2-p4',
        target: 'Ideally by …',
        meaning: 'Gives a deadline politely; "at the latest" makes it firm.',
        example: { target: 'Ideally by Wednesday, and Thursday morning at the latest.', meaning: 'Deadline.' },
      },
      {
        id: 'en-w07-l2-p5',
        target: 'Let me know if anything is unclear.',
        meaning: 'Invites questions and closes the explanation.',
        example: { target: 'The files are in the shared folder. Let me know if anything is unclear.', meaning: 'Closing.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w07-l2-q1',
        prompt: 'Which task explanation is clearest?',
        options: [
          'Can you do the thing for the stuff, soon-ish?',
          'Could you edit the open-house video? The goal is to post it on Friday, so ideally by Thursday noon.',
          'Video. Edit. Fast.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w07-l2-q2',
        prompt: 'Complete: "Could you take ___ of the client call tomorrow?"',
        answers: ['care'],
      },
      {
        kind: 'typed',
        id: 'en-w07-l2-q3',
        prompt: 'Complete: "Ideally by Monday, and Tuesday at the ___." (firm deadline)',
        answers: ['latest'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w07-l2-q4',
        prompt: 'Explain a task to a colleague in four sentences: request, goal, exact output, deadline + invitation for questions.',
        modelAnswer: "Could you take care of the photos for the new listing? The goal is to have the ad live by Monday. What I need from you is ten edited photos in landscape format. Ideally by Friday — let me know if anything is unclear.",
      },
    ],
    speaking: {
      prompt: 'Explain a real task to an imagined colleague in 60–90 seconds. Include the goal, the exact output, where to find materials and the deadline. Finish by inviting questions.',
      seconds: 90,
    },
    realLife: 'The next time you ask someone for help, include the goal and the deadline in your request.',
    reviewIds: ['en-w07-l1-p3', 'en-w06-l5-p3', 'en-w03-l2-p5'],
    english: {
      examples: [
        { weak: 'Do the photos, okay?', better: 'Could you edit the photos for the villa listing?', note: 'Polite request + specific task.' },
        { weak: 'As soon as possible, whenever.', better: 'Ideally by Thursday at 3 p.m.', note: 'A real deadline prevents confusion.' },
        { weak: 'Just make it good.', better: 'What I need from you is a 30-second cut with subtitles.', note: 'Describe the output exactly.' },
      ],
      readAloud:
        "Could you take care of the newsletter this week? / The goal is to announce the open house. / What I need from you / is a short headline and three photos. / Ideally by Wednesday. / Let me know if anything is unclear.",
      rewrite: {
        original: 'So, um, can you maybe, like, do the post thing for the new building, you know, with the pictures and stuff, whenever, but kind of soon?',
        sample: 'Could you create the post for the new building, using the photos from Monday? Ideally by tomorrow afternoon.',
      },
    },
  },
  {
    ...META,
    id: 'en-w07-l3',
    week: 7,
    order: 33,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Giving clear step-by-step instructions',
    objective: 'Give instructions in a clear order using imperatives and checks.',
    minutes: 12,
    prerequisites: ['en-w07-l2'],
    explanation:
      "Instructions are easiest to follow when each step is one short imperative sentence: 'Open the folder. Choose the template.' Add warnings with 'Make sure…' and 'Don't forget…'. Pause after each step if the person is doing it live. Check understanding at the end rather than after every sentence.",
    vocab: [
      {
        id: 'en-w07-l3-p1',
        target: 'Start by …ing',
        meaning: 'Introduces the first step.',
        example: { target: 'Start by opening the video template.', meaning: 'First step.' },
      },
      {
        id: 'en-w07-l3-p2',
        target: 'Make sure (that) …',
        meaning: 'Highlights something important.',
        example: { target: 'Make sure the logo is in the bottom right corner.', meaning: 'Important check.' },
      },
      {
        id: 'en-w07-l3-p3',
        target: "Don't forget to …",
        meaning: 'Reminds someone of a step that is easy to miss.',
        example: { target: "Don't forget to add the phone number at the end.", meaning: 'Reminder.' },
      },
      {
        id: 'en-w07-l3-p4',
        target: "When you've finished, …",
        meaning: 'Says what to do after the task.',
        example: { target: "When you've finished, send me the link.", meaning: 'Final step.' },
      },
      {
        id: 'en-w07-l3-p5',
        target: 'Double-check …',
        meaning: 'Asks someone to check carefully a second time.',
        example: { target: 'Double-check the prices before you publish.', meaning: 'Quality check.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w07-l3-q1',
        prompt: 'Which instruction is clearest?',
        options: [
          'So you might want to maybe think about possibly opening the file.',
          'Open the file and choose "Export".',
          'File, open, export, and things.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w07-l3-q2',
        prompt: 'Complete: "Start ___ logging in to the ads account."',
        answers: ['by'],
      },
      {
        kind: 'typed',
        id: 'en-w07-l3-q3',
        prompt: 'Complete: "Don\'t ___ to save your changes."',
        answers: ['forget'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w07-l3-q4',
        prompt: 'Write five-step instructions for scheduling a post on a social platform you use.',
        modelAnswer: "Start by opening the page's planning tool. Create a new post and upload the video. Make sure the caption has the contact number. Choose the date and time. When you've finished, click 'Schedule' and double-check the preview.",
      },
    ],
    speaking: {
      prompt: 'Give spoken instructions for a task you know well (making coffee, uploading a video, preparing a room for filming) in 60–90 seconds. One step per sentence, with a short pause after each.',
      seconds: 90,
    },
    writing: 'Write a short checklist (5–7 steps) for a task a new colleague might need to do.',
    realLife: 'Create a simple step-by-step note for one repeated task at work. It will save you explaining it again.',
    reviewIds: ['en-w07-l2-p5', 'en-w06-l5-p2'],
    english: {
      examples: [
        { weak: 'You could maybe, if you want, click the button.', better: 'Click the blue "Publish" button.', note: 'Imperatives are clear and polite enough for instructions.' },
        { weak: 'Check it, the thing, check it again.', better: 'Double-check the address in the caption.', note: 'Say exactly what to check.' },
        { weak: 'And after, when it is done and finished, you, like, send.', better: "When you've finished, send me the link.", note: 'One tidy final step.' },
      ],
      readAloud:
        "Start by opening the shared folder. / Choose the template called 'Open House'. / Replace the photo and the date. / Make sure the logo is visible. / Don't forget to add the address. / When you've finished, / send it to me for review.",
      rewrite: {
        original: 'So you kind of go into the thing, the folder, and, like, there is a file, you open it and change stuff, the photos and things, and then, um, save it somewhere, yeah.',
        sample: 'Open the shared folder and find the template. Replace the photos, then save the file in the "Ready" folder.',
      },
    },
  },
  {
    ...META,
    id: 'en-w07-l4',
    week: 7,
    order: 34,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Answering a customer question',
    objective: 'Answer customer questions directly, honestly and politely — including when you do not know the answer.',
    minutes: 14,
    prerequisites: ['en-w07-l3'],
    explanation:
      "Customers want a direct answer first, then details. If you do not know, say so honestly and promise a specific follow-up — this builds more trust than guessing. Thank people for questions, keep a warm tone, and end by checking whether they need anything else.",
    vocab: [
      {
        id: 'en-w07-l4-p1',
        target: 'Thanks for asking. The short answer is …',
        meaning: 'Gives a direct answer first.',
        example: { target: 'Thanks for asking. The short answer is yes, pets are allowed.', meaning: 'Direct answer.' },
      },
      {
        id: 'en-w07-l4-p2',
        target: "I'm not sure, but I'll find out and get back to you by …",
        meaning: 'Honest response with a specific follow-up time.',
        example: { target: "I'm not sure, but I'll find out and get back to you by tomorrow morning.", meaning: 'Handling an unknown.' },
      },
      {
        id: 'en-w07-l4-p3',
        target: 'To give you a bit more detail, …',
        meaning: 'Adds detail after the direct answer.',
        example: { target: 'To give you a bit more detail, small pets are allowed with a signed agreement.', meaning: 'Extra detail.' },
      },
      {
        id: 'en-w07-l4-p4',
        target: 'I understand your concern.',
        meaning: 'Acknowledges a worry before answering.',
        example: { target: 'I understand your concern about noise. The bedrooms face the garden side.', meaning: 'Showing empathy.' },
      },
      {
        id: 'en-w07-l4-p5',
        target: 'Is there anything else I can help you with?',
        meaning: 'A polite, standard closing.',
        example: { target: 'I hope that helps. Is there anything else I can help you with?', meaning: 'Closing.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w07-l4-q1',
        prompt: 'A customer asks something you are not sure about. What is best?',
        options: [
          'Guess, so you look confident',
          "Say you're not sure and promise to reply by a specific time",
          'Ignore the question',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w07-l4-q2',
        prompt: 'Complete: "I\'ll find out and get ___ to you by Friday."',
        answers: ['back'],
      },
      {
        kind: 'match',
        id: 'en-w07-l4-q3',
        prompt: 'Match each situation to a phrase.',
        pairs: [
          { left: 'You know the answer', right: 'Thanks for asking. The short answer is …' },
          { left: "You don't know yet", right: "I'm not sure, but I'll find out …" },
          { left: 'The customer is worried', right: 'I understand your concern.' },
          { left: 'Ending', right: 'Is there anything else I can help you with?' },
        ],
      },
    ],
    roleplay: [
      {
        id: 'en-w07-l4-n1',
        speaker: 'Customer (chat or phone)',
        target: 'Hi, I saw your video about the garden apartments. Are they still available?',
        meaning: 'A potential buyer asks about availability.',
        choices: [
          {
            text: 'Thanks for asking. The short answer is yes — three garden apartments are still available.',
            meaning: 'Direct, specific answer.',
            next: 'en-w07-l4-n2',
            ok: true,
            feedback: 'Direct answer first. Excellent.',
          },
          {
            text: 'Well, it depends, there are many things, some are, some maybe not, it is complicated.',
            meaning: 'Unclear.',
            next: 'en-w07-l4-n2',
            ok: false,
            feedback: 'Give the short answer first, then details.',
          },
        ],
      },
      {
        id: 'en-w07-l4-n2',
        speaker: 'Customer',
        target: "I'm a bit worried about noise. Is it near a main road?",
        meaning: 'The customer shares a concern.',
        choices: [
          {
            text: 'I understand your concern. The building is one street back from the main road, and the garden units face the courtyard.',
            meaning: 'Empathy then facts.',
            next: 'en-w07-l4-n3',
            ok: true,
            feedback: 'You acknowledged the worry and gave facts.',
          },
          {
            text: "Don't worry about it, it's fine, everybody loves it.",
            meaning: 'Dismisses the concern.',
            next: 'en-w07-l4-n3',
            ok: false,
            feedback: 'Acknowledge the concern and give specific information.',
          },
        ],
      },
      {
        id: 'en-w07-l4-n3',
        speaker: 'Customer',
        target: 'What are the monthly service charges?',
        meaning: 'A question you may not know the answer to.',
        choices: [
          {
            text: "I'm not sure of the exact figure, but I'll check with the developer and get back to you by tomorrow at noon.",
            meaning: 'Honest with a specific follow-up.',
            next: 'en-w07-l4-n4',
            ok: true,
            feedback: 'Honest and reliable — a specific time builds trust.',
          },
          {
            text: 'Oh, very low, almost nothing, I think.',
            meaning: 'A guess that may be wrong.',
            next: 'en-w07-l4-n4',
            ok: false,
            feedback: 'Never guess numbers. Promise to check instead.',
          },
        ],
      },
      {
        id: 'en-w07-l4-n4',
        speaker: 'Customer',
        target: "Great, thank you. That's all for now.",
        meaning: 'The customer is ending.',
        choices: [
          {
            text: "You're welcome. I'll send the service-charge details tomorrow. Have a lovely evening.",
            meaning: 'Confirms the follow-up and closes warmly.',
            next: null,
            ok: true,
            feedback: 'Professional and warm.',
          },
          {
            text: 'Okay.',
            meaning: 'Abrupt.',
            next: null,
            ok: false,
            feedback: 'Confirm your follow-up and close warmly.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Answer three customer questions aloud (about 30 seconds each): "Is parking included?", "Can I visit this weekend?", and one you do not know the answer to. Use a direct answer first, and an honest follow-up promise for the unknown.',
      seconds: 90,
    },
    realLife: 'Next time you are asked something you do not know at work, use "I\'ll find out and get back to you by…" and keep the promise.',
    reviewIds: ['en-w02-l5-p4', 'en-w07-l1-p2', 'en-w04-l1-p4'],
    english: {
      examples: [
        { weak: 'Hmm, maybe, I think, possibly, yes?', better: 'Yes, it is available from March.', note: 'Direct answer first.' },
        { weak: 'No idea.', better: "I'm not sure, but I'll check and reply by 5 p.m.", note: 'Honest and helpful.' },
        { weak: 'Relax, it is no problem.', better: 'I understand your concern. Let me explain how security works in the building.', note: 'Acknowledge, then explain.' },
      ],
      readAloud:
        "Thanks for asking. / The short answer is yes. / To give you a bit more detail, / the apartment comes with one parking space / and a storage room. / Is there anything else / I can help you with?",
      rewrite: {
        original: 'Um, yeah, the parking, I think, like, maybe there is, but, you know, I am not sure, maybe ask later or something.',
        sample: "I'm not sure whether parking is included. I'll check and get back to you by this afternoon.",
      },
    },
  },
  {
    ...META,
    id: 'en-w07-l5',
    week: 7,
    order: 35,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Summarising decisions at the end of a meeting',
    objective: 'Recap what was agreed, who does what, and by when.',
    minutes: 13,
    prerequisites: ['en-w07-l4'],
    explanation:
      "A short recap at the end of a meeting prevents confusion. List the decisions, then the action points in the form 'person + action + deadline'. Ask if anything is missing. This is a great moment to speak up even if you were quiet earlier — a clear summary shows leadership.",
    vocab: [
      {
        id: 'en-w07-l5-p1',
        target: 'So, to recap, …',
        meaning: 'Starts a summary of the meeting.',
        example: { target: 'So, to recap, we are going ahead with the video campaign.', meaning: 'Recapping.' },
      },
      {
        id: 'en-w07-l5-p2',
        target: "We've agreed to …",
        meaning: 'States a decision.',
        example: { target: "We've agreed to move the launch to the 15th.", meaning: 'Decision.' },
      },
      {
        id: 'en-w07-l5-p3',
        target: '… will … by …',
        meaning: 'Action point: person + action + deadline.',
        example: { target: 'Ahmed will send the brief to the agency by Tuesday.', meaning: 'Action point.' },
      },
      {
        id: 'en-w07-l5-p4',
        target: 'Have I missed anything?',
        meaning: 'Invites corrections or additions.',
        example: { target: "That's everything on my list. Have I missed anything?", meaning: 'Checking.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w07-l5-q1',
        prompt: 'Which action point is complete?',
        options: ['Someone should do the photos.', 'Photos — soon.', 'Lina will finish the photos by Thursday.'],
        answerIndex: 2,
        explanation: 'Person + action + deadline.',
      },
      {
        kind: 'typed',
        id: 'en-w07-l5-q2',
        prompt: 'Complete: "So, to ___, we have two decisions and three action points."',
        answers: ['recap', 'summarise', 'summarize', 'sum up'],
      },
      {
        kind: 'typed',
        id: 'en-w07-l5-q3',
        prompt: 'Complete: "Have I ___ anything?"',
        answers: ['missed', 'forgotten'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w07-l5-q4',
        prompt: 'Write a meeting recap for this situation: the team decided to launch a new video series on Monday; Sara writes scripts by Friday; you film on Saturday.',
        modelAnswer: "So, to recap, we've agreed to launch the new video series on Monday. Sara will write the scripts by Friday, and I will film on Saturday. Have I missed anything?",
      },
    ],
    speaking: {
      prompt: 'Imagine a 30-minute marketing meeting just ended. Give a 60–90 second recap: two decisions and three action points (person + action + deadline). Finish with "Have I missed anything?"',
      seconds: 90,
    },
    writing: 'Write a short follow-up message after a meeting with decisions and action points.',
    realLife: 'Offer to give the recap at the end of your next meeting, or send a written recap afterwards.',
    reviewIds: ['en-w07-l2-p4', 'en-w04-l5-p3', 'en-w06-l1-p4'],
    english: {
      examples: [
        { weak: 'So yeah, we talked about stuff, good meeting.', better: "So, to recap, we've agreed on the new budget and the launch date.", note: 'Name the decisions.' },
        { weak: 'And somebody does the ads, maybe.', better: 'Karim will set up the ads by Wednesday.', note: 'Person + action + deadline.' },
        { weak: 'Okay, bye, done.', better: 'Have I missed anything? … Great, thanks, everyone.', note: 'Check before closing.' },
      ],
      readAloud:
        "So, to recap. / We've agreed to focus on video this month. / Mona will write three scripts by Thursday. / I will film on Saturday. / Ben will schedule the posts by Monday. / Have I missed anything?",
      rewrite: {
        original: 'Okay, so, um, we said, like, the campaign is happening and stuff, and someone will do the videos and the posts, and, you know, soon, yeah?',
        sample: "To recap, we've agreed to launch the campaign. I'll make the videos by Friday, and Rana will schedule the posts by Monday.",
      },
    },
  },
];
