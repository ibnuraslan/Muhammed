import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 8 — Speaking at work II: campaign ideas, channel planning, video scripts, client calls, updates. */
export const EN_WEEK_08: Lesson[] = [
  {
    ...META,
    id: 'en-w08-l1',
    week: 8,
    order: 36,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Presenting a campaign idea',
    objective: 'Pitch a campaign idea to your team in a clear, short structure.',
    minutes: 14,
    prerequisites: ['en-w07-l5'],
    explanation:
      "When you share an idea, structure it: the idea in one sentence, how it would work, why it helps, and an invitation for feedback. Starting with 'The idea is simple' forces you to make it simple. Inviting thoughts at the end shows confidence, not weakness.",
    vocab: [
      {
        id: 'en-w08-l1-p1',
        target: "I'd like to propose …",
        meaning: 'Introduces an idea formally but warmly.',
        example: { target: "I'd like to propose a 'Meet the Neighbours' video series.", meaning: 'Proposing.' },
      },
      {
        id: 'en-w08-l1-p2',
        target: 'The idea is simple: …',
        meaning: 'Gives the idea in one sentence.',
        example: { target: 'The idea is simple: residents show their favourite local spots.', meaning: 'One-line idea.' },
      },
      {
        id: 'en-w08-l1-p3',
        target: "Here's how it would work.",
        meaning: 'Moves to the practical details.',
        example: { target: "Here's how it would work. We film one resident every week.", meaning: 'Details.' },
      },
      {
        id: 'en-w08-l1-p4',
        target: 'The main benefit is …',
        meaning: 'Explains why the idea is worth doing.',
        example: { target: 'The main benefit is that buyers see real life in the community.', meaning: 'Benefit.' },
      },
      {
        id: 'en-w08-l1-p5',
        target: "I'd love to hear your thoughts.",
        meaning: 'Invites feedback.',
        example: { target: "That's the outline. I'd love to hear your thoughts.", meaning: 'Inviting feedback.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w08-l1-q1',
        prompt: 'What is the best order for presenting an idea?',
        options: ['Benefit → details → idea → silence', 'Idea → how it works → benefit → invite feedback', 'Details → details → details'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w08-l1-q2',
        prompt: 'Complete: "I\'d like to ___ a new approach to our open-house videos."',
        answers: ['propose', 'suggest', 'share', 'present'],
      },
      {
        kind: 'typed',
        id: 'en-w08-l1-q3',
        prompt: 'Complete: "The main ___ is that it costs almost nothing to produce."',
        answers: ['benefit', 'advantage'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w08-l1-q4',
        prompt: 'Write a five-sentence pitch for a campaign idea using the phrases from this lesson.',
        modelAnswer: "I'd like to propose a weekly 'Ask an Agent' live session. The idea is simple: viewers send questions and an agent answers them live. Here's how it would work: we collect questions on Monday and go live on Thursday evening. The main benefit is that we build trust before people contact us. I'd love to hear your thoughts.",
      },
    ],
    speaking: {
      prompt: 'Pitch a campaign or content idea to your team in 90 seconds using the five-part structure. Speak slowly at the start — the first sentence matters most.',
      seconds: 90,
    },
    writing: 'Write a one-paragraph idea proposal you could send before a meeting.',
    realLife: 'Bring one small idea to a meeting or chat this week and present it with "The idea is simple…".',
    reviewIds: ['en-w07-l1-p4', 'en-w07-l1-p1', 'en-w04-l3-p3'],
    english: {
      examples: [
        { weak: 'So I was thinking, maybe, if it is okay, we could, like, do something with videos?', better: "I'd like to propose a short video series for the new tower.", note: 'Confident and specific.' },
        { weak: 'It will be amazing and super good.', better: 'The main benefit is that each video can be reused in ads.', note: 'A concrete benefit is more convincing.' },
        { weak: 'So, yeah, what do you think, or not?', better: "I'd love to hear your thoughts.", note: 'A warm, confident invitation.' },
      ],
      readAloud:
        "I'd like to propose a new series. / The idea is simple: / one room, / one minute, / one useful tip. / Here's how it would work. / We film every Tuesday / and post every Thursday. / I'd love to hear your thoughts.",
      rewrite: {
        original: 'Okay so I have this idea, it is, like, maybe a bit weird, but, um, we could do, you know, videos of the people who live there and stuff, and it could be good, maybe, I don\'t know.',
        sample: "I'd like to propose a resident video series. Each video features one resident and their favourite part of the neighbourhood. I think it would make our listings feel more real.",
      },
    },
  },
  {
    ...META,
    id: 'en-w08-l2',
    week: 8,
    order: 37,
    level: 'intermediate',
    topic: 'Video channel',
    title: 'Planning channel content and hooks',
    objective: 'Plan video topics and write honest, clear opening hooks.',
    minutes: 13,
    prerequisites: ['en-w08-l1'],
    explanation:
      "A hook is the first sentence of a video. It should tell viewers why to keep watching — clearly and honestly. Good hooks promise something specific (a tip, a story, a mistake to avoid) and then deliver it. Avoid clickbait and invented facts; trust grows when the video matches the promise.",
    vocab: [
      {
        id: 'en-w08-l2-p1',
        target: 'Three mistakes to avoid when …',
        meaning: 'A list-style hook that promises useful advice.',
        example: { target: 'Three mistakes to avoid when you view an apartment.', meaning: 'Hook.' },
      },
      {
        id: 'en-w08-l2-p2',
        target: 'In the next 30 seconds, …',
        meaning: 'Sets a short, clear time promise.',
        example: { target: "In the next 30 seconds, I'll show you how to check a flat for damp.", meaning: 'Hook.' },
      },
      {
        id: 'en-w08-l2-p3',
        target: 'If you are …, this is for you.',
        meaning: 'Calls out a specific audience.',
        example: { target: 'If you are buying your first home, this is for you.', meaning: 'Audience hook.' },
      },
      {
        id: 'en-w08-l2-p4',
        target: "Here's what most people miss about …",
        meaning: 'Promises an overlooked detail (only use it if you really deliver one).',
        example: { target: "Here's what most people miss about service charges.", meaning: 'Curiosity hook.' },
      },
      {
        id: 'en-w08-l2-p5',
        target: 'a content calendar',
        meaning: 'A plan showing what you will post and when.',
        example: { target: "Let's fill the content calendar for next month.", meaning: 'Planning term.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w08-l2-q1',
        prompt: 'Which hook is clear and honest?',
        options: [
          'This SHOCKING secret will change your life forever!!!',
          'If you are renting for the first time, here are three questions to ask the landlord.',
          'So, um, hi, today, like, I will talk about some stuff, maybe.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w08-l2-q2',
        prompt: 'Complete: "If you are moving with children, this is ___ you."',
        answers: ['for'],
      },
      {
        kind: 'match',
        id: 'en-w08-l2-q3',
        prompt: 'Match each hook type to an example.',
        pairs: [
          { left: 'List', right: 'Three mistakes to avoid when hiring movers.' },
          { left: 'Time promise', right: "In the next 30 seconds, I'll show you a quick lighting trick." },
          { left: 'Audience call-out', right: 'If you work from home, this is for you.' },
          { left: 'Curiosity', right: "Here's what most people miss about balconies." },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w08-l2-q4',
        prompt: 'Plan four video topics for your channel next month and write one hook for each.',
        modelAnswer: "1) 'Three mistakes to avoid when you view a flat.' 2) 'If you're new to the city, this is for you: four neighbourhoods explained.' 3) 'In the next 30 seconds, I'll show you how to read a floor plan.' 4) 'Here's what most people miss about building maintenance.'",
      },
    ],
    speaking: {
      prompt: 'Say five different hooks aloud for the same video topic. Pause one second after each. Choose your best one and explain to yourself why it works (about 60 seconds total).',
      seconds: 60,
    },
    writing: 'Draft a simple four-week content calendar: one topic and one hook per week.',
    realLife: 'Rewrite the first sentence of your next video or post using one hook pattern from this lesson.',
    reviewIds: ['en-w03-l1-p3', 'en-w05-l2-p4', 'en-w06-l2-p1'],
    english: {
      examples: [
        { weak: 'Hi guys, so, um, today I want to maybe talk about apartments and stuff.', better: 'Three things to check before you rent an apartment.', note: 'Start with the value, not the warm-up.' },
        { weak: 'The best tip ever that nobody knows!!!', better: "Here's a simple tip for brighter property photos.", note: 'Honest promises build long-term trust.' },
        { weak: 'This video is for everyone who, like, exists.', better: 'If you are selling your first home, this is for you.', note: 'A specific audience feels personal.' },
      ],
      readAloud:
        "If you are buying your first home, / this is for you. / In the next thirty seconds, / I'll show you three questions / to ask at every viewing. / Let's start with the most important one.",
      rewrite: {
        original: 'Hey everyone, welcome back, so today, um, I am going to, like, talk about some things about renting, you know, tips and stuff, so let\'s go, basically.',
        sample: 'Renting for the first time? Here are three tips that will save you money.',
      },
    },
  },
  {
    ...META,
    id: 'en-w08-l3',
    week: 8,
    order: 38,
    level: 'intermediate',
    topic: 'Video channel',
    title: 'Scripting a short video: hook → value → call to action',
    objective: 'Write and deliver a 45–60 second script with a hook, clear value and a call to action.',
    minutes: 15,
    prerequisites: ['en-w08-l2'],
    explanation:
      "Short videos work well with a three-part script: a hook (why watch), the value (the tip, story or tour), and a call to action (what to do next). Write the script in short spoken sentences, read it aloud, and cut every word that does not help. Mark pauses with ' / ' — pauses on camera look confident.",
    vocab: [
      {
        id: 'en-w08-l3-p1',
        target: "Today I'll show you …",
        meaning: 'States the value of the video clearly.',
        example: { target: "Today I'll show you a two-bedroom flat with a hidden study.", meaning: 'Value promise.' },
      },
      {
        id: 'en-w08-l3-p2',
        target: "Here's why that matters.",
        meaning: 'Connects a feature to the viewer\'s life.',
        example: { target: "The bedrooms face east. Here's why that matters: morning light, cooler evenings.", meaning: 'Explaining relevance.' },
      },
      {
        id: 'en-w08-l3-p3',
        target: 'If you found this useful, …',
        meaning: 'A soft lead-in to a call to action.',
        example: { target: 'If you found this useful, share it with a friend who is house-hunting.', meaning: 'Call to action.' },
      },
      {
        id: 'en-w08-l3-p4',
        target: 'Send us a message to …',
        meaning: 'A direct call to action for enquiries.',
        example: { target: 'Send us a message to book a private viewing.', meaning: 'Call to action.' },
      },
      {
        id: 'en-w08-l3-p5',
        target: 'a call to action (CTA)',
        meaning: 'The clear next step you ask viewers to take.',
        example: { target: 'Every video should end with one simple call to action.', meaning: 'Marketing term.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w08-l3-q1',
        prompt: 'How many calls to action should a short video usually have?',
        options: ['One clear one', 'Five different ones', 'None'],
        answerIndex: 0,
        explanation: 'One clear next step is easier for viewers to follow.',
      },
      {
        kind: 'typed',
        id: 'en-w08-l3-q2',
        prompt: 'Complete: "Here\'s why that ___." (connects a feature to the viewer)',
        answers: ['matters'],
      },
      {
        kind: 'match',
        id: 'en-w08-l3-q3',
        prompt: 'Match each script line to its section.',
        pairs: [
          { left: 'Looking for a flat with a garden?', right: 'Hook' },
          { left: "Today I'll show you three ground-floor homes.", right: 'Value promise' },
          { left: "Here's why that matters: more space for kids.", right: 'Value' },
          { left: 'Send us a message to book a viewing.', right: 'Call to action' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w08-l3-q4',
        prompt: 'Write a 6–8 sentence script for a 45-second property or tips video. Mark pauses with /.',
        modelAnswer: "Want more light in a small flat? / Today I'll show you three simple tricks. / First, move large furniture away from the window. / Second, use one big mirror opposite the light. / Third, choose pale curtains. / Here's why that matters: / brighter rooms look bigger in photos and in person. / If you found this useful, / follow the page for a new tip every week.",
      },
    ],
    speaking: {
      prompt: 'Record or perform your script from the self-check (45–60 seconds). Speak to the camera as if to one friend. Keep the pauses. Recording is optional and private.',
      seconds: 60,
    },
    writing: 'Write a second script for a different topic, then cut it by 20% without losing meaning.',
    realLife: 'If you publish videos, use the hook → value → CTA structure in your next one.',
    reviewIds: ['en-w08-l2-p3', 'en-w06-l3-p3', 'en-w03-l5-p1'],
    english: {
      examples: [
        { weak: 'So this is the flat and here is a room and here is another room and…', better: "Today I'll show you the room that sells this flat: the kitchen.", note: 'Lead with the most valuable part.' },
        { weak: 'It has east-facing windows.', better: "The bedroom faces east. Here's why that matters: you wake up with natural light.", note: 'Feature → benefit.' },
        { weak: 'Like, follow, comment, share, message, visit, subscribe…', better: 'Send us a message to book a viewing.', note: 'One CTA is clearer than many.' },
      ],
      readAloud:
        "Looking for a quiet home near the city? / Today I'll show you a flat / just ten minutes from downtown. / The bedroom faces the garden. / Here's why that matters: / no traffic noise at night. / Send us a message / to book a viewing.",
      rewrite: {
        original: 'Hi so, um, this is a video about, like, the apartment, it is nice, and it has stuff, and, um, the kitchen is good, and, yeah, call us or message or whatever, thanks, bye.',
        sample: "Today I'll show you a bright apartment with a modern kitchen. If you'd like to see it in person, send us a message.",
      },
    },
  },
  {
    ...META,
    id: 'en-w08-l4',
    week: 8,
    order: 39,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Arranging a viewing by phone',
    objective: 'Arrange and confirm an appointment on the phone, including checking details you did not catch.',
    minutes: 14,
    prerequisites: ['en-w08-l3'],
    explanation:
      "On the phone, misunderstandings happen easily, especially with names, numbers and times. Suggest options with 'Would … work for you?', ask people to repeat or spell things without embarrassment, and always confirm the details at the end. Asking someone to repeat is professional, not a weakness.",
    vocab: [
      {
        id: 'en-w08-l4-p1',
        target: "I'd like to arrange …",
        meaning: 'States the purpose of a call to schedule something.',
        example: { target: "I'd like to arrange a viewing of the villa.", meaning: 'Arranging.' },
      },
      {
        id: 'en-w08-l4-p2',
        target: 'Would … work for you?',
        meaning: 'Suggests a time politely.',
        example: { target: 'Would Saturday at eleven work for you?', meaning: 'Suggesting a time.' },
      },
      {
        id: 'en-w08-l4-p3',
        target: 'Sorry, could you repeat that, please?',
        meaning: 'Asks someone to say something again.',
        example: { target: 'Sorry, the line is a bit weak. Could you repeat that, please?', meaning: 'Clarifying.' },
      },
      {
        id: 'en-w08-l4-p4',
        target: 'Could you spell that for me?',
        meaning: 'Asks for the spelling of a name or email.',
        example: { target: 'Could you spell your surname for me?', meaning: 'Checking names.' },
      },
      {
        id: 'en-w08-l4-p5',
        target: 'Let me just confirm the details: …',
        meaning: 'Repeats key information to avoid mistakes.',
        example: { target: 'Let me just confirm the details: Saturday the 12th, at 11 a.m., at the Pine Road villa.', meaning: 'Confirming.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w08-l4-q1',
        prompt: 'You did not catch the caller\'s email address. What should you do?',
        options: ['Guess it', 'Ask them to spell it, then read it back', 'Ignore it and hope they call again'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w08-l4-q2',
        prompt: 'Complete: "Would Thursday afternoon ___ for you?"',
        answers: ['work', 'suit'],
      },
      {
        kind: 'typed',
        id: 'en-w08-l4-q3',
        prompt: 'Complete: "Let me just ___ the details."',
        answers: ['confirm', 'check', 'repeat'],
      },
    ],
    roleplay: [
      {
        id: 'en-w08-l4-n1',
        speaker: 'Caller',
        target: "Hello, I'm calling about the townhouse on Maple Lane. Can I see it?",
        meaning: 'A caller wants to view a property.',
        choices: [
          {
            text: "Of course. I'd be happy to arrange a viewing. Would Saturday morning work for you?",
            meaning: 'Positive and suggests a time.',
            next: 'en-w08-l4-n2',
            ok: true,
            feedback: 'Helpful and specific.',
          },
          {
            text: 'Yeah, sure, whenever, like, maybe some day.',
            meaning: 'Vague.',
            next: 'en-w08-l4-n2',
            ok: false,
            feedback: 'Suggest a specific time with "Would … work for you?"',
          },
        ],
      },
      {
        id: 'en-w08-l4-n2',
        speaker: 'Caller',
        target: "Saturday's good. My name is Siobhan Kerrigan.",
        meaning: 'The caller gives a name that may be hard to spell.',
        choices: [
          {
            text: 'Thank you. Could you spell your first name for me, please?',
            meaning: 'Politely checks spelling.',
            next: 'en-w08-l4-n3',
            ok: true,
            feedback: 'Checking spelling is professional and avoids mistakes.',
          },
          {
            text: 'Okay, got it. (You are not sure how to write it.)',
            meaning: 'Pretends to understand.',
            next: 'en-w08-l4-n3',
            ok: false,
            feedback: 'It is completely normal to ask for spelling. Pretending can cause problems later.',
          },
        ],
      },
      {
        id: 'en-w08-l4-n3',
        speaker: 'Caller',
        target: 'S-I-O-B-H-A-N. And my number is 0-7-…(the line breaks up)',
        meaning: 'The line is unclear.',
        choices: [
          {
            text: 'Sorry, the line broke up. Could you repeat the number, please?',
            meaning: 'Asks for repetition calmly.',
            next: 'en-w08-l4-n4',
            ok: true,
            feedback: 'Clear and calm.',
          },
          {
            text: 'Um… yes… okay… numbers… fine.',
            meaning: 'Does not get the information.',
            next: 'en-w08-l4-n4',
            ok: false,
            feedback: 'Ask them to repeat — you need the number to confirm the viewing.',
          },
        ],
      },
      {
        id: 'en-w08-l4-n4',
        speaker: 'Caller',
        target: '(repeats the number) Is that everything?',
        meaning: 'The caller is ready to finish.',
        choices: [
          {
            text: "Let me just confirm the details: Siobhan, Saturday at ten, at the Maple Lane townhouse. I'll send you a confirmation message today.",
            meaning: 'Confirms everything and states next step.',
            next: null,
            ok: true,
            feedback: 'A perfect confirmation.',
          },
          {
            text: 'Yes, okay, bye.',
            meaning: 'No confirmation.',
            next: null,
            ok: false,
            feedback: 'Always confirm name, date, time and place before ending.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Act out both sides of a phone call arranging a viewing (or a video shoot) for about 90 seconds. Include a spelling check, a repeat request and a full confirmation.',
      seconds: 90,
    },
    realLife: 'In your next call where details matter, finish with "Let me just confirm the details…".',
    reviewIds: ['en-w02-l5-p1', 'en-w02-l5-p2', 'en-w07-l4-p2'],
    english: {
      examples: [
        { weak: 'What? Again?', better: 'Sorry, could you repeat that, please?', note: 'Polite and professional.' },
        { weak: 'Come any time.', better: 'Would Tuesday at 4 p.m. work for you?', note: 'Specific options make decisions easier.' },
        { weak: 'Okay, see you.', better: "Let me just confirm: Tuesday at 4 p.m., 15 Palm Street. See you then.", note: 'Confirm before you close.' },
      ],
      readAloud:
        "I'd like to arrange a viewing for you. / Would Friday at five work for you? / Sorry, / could you spell your email for me? / Let me just confirm the details: / Friday, / five o'clock, / at the Cedar Court apartment.",
      rewrite: {
        original: 'Yeah so you can come, like, Friday maybe, or Saturday, whatever, and, um, what is your name again, sorry, okay, yeah, I will, like, write it, okay, bye.',
        sample: "Would Friday or Saturday work for you? Could you spell your name for me, please? Great — I'll send a confirmation today.",
      },
    },
  },
  {
    ...META,
    id: 'en-w08-l5',
    week: 8,
    order: 40,
    level: 'intermediate',
    topic: 'Speaking at work',
    title: 'Giving a weekly update in a meeting',
    objective: 'Give a structured weekly update: progress, issues and next steps.',
    minutes: 13,
    prerequisites: ['en-w08-l4'],
    explanation:
      "A weekly update is a regular chance to practise clear speech. Use a fixed shape: what you did, whether you are on track, anything to flag, and the focus for next week. Keep it under 90 seconds. Flag problems early and calmly, with a suggested solution if you have one.",
    vocab: [
      {
        id: 'en-w08-l5-p1',
        target: 'This week, I/we …',
        meaning: 'Opens the update with progress.',
        example: { target: 'This week, we published four videos and launched the new ad.', meaning: 'Progress.' },
      },
      {
        id: 'en-w08-l5-p2',
        target: 'on track / behind schedule / ahead of schedule',
        meaning: 'Describes progress against the plan.',
        example: { target: 'The website update is on track, but the brochure is slightly behind schedule.', meaning: 'Status.' },
      },
      {
        id: 'en-w08-l5-p3',
        target: 'One thing to flag is …',
        meaning: 'Introduces a risk or problem calmly.',
        example: { target: 'One thing to flag is that the photographer is away next week.', meaning: 'Flagging an issue.' },
      },
      {
        id: 'en-w08-l5-p4',
        target: 'Next week, the focus is …',
        meaning: 'Gives the plan for the coming week.',
        example: { target: 'Next week, the focus is the open-house campaign.', meaning: 'Next steps.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w08-l5-q1',
        prompt: 'The brochure will be two days late. Which phrase fits?',
        options: ['ahead of schedule', 'on track', 'slightly behind schedule'],
        answerIndex: 2,
      },
      {
        kind: 'typed',
        id: 'en-w08-l5-q2',
        prompt: 'Complete: "One thing to ___ is that the budget runs out on the 20th."',
        answers: ['flag', 'mention', 'note'],
      },
      {
        kind: 'typed',
        id: 'en-w08-l5-q3',
        prompt: 'Complete: "Next week, the ___ is the new listing."',
        answers: ['focus', 'priority'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w08-l5-q4',
        prompt: 'Write a four-sentence weekly update using all four phrases from this lesson.',
        modelAnswer: 'This week, I finished the scripts for the new series and filmed two episodes. Overall, we are on track for the launch. One thing to flag is that the client has not approved the music yet. Next week, the focus is editing and scheduling the first three posts.',
      },
    ],
    speaking: {
      prompt: 'Give a 60–90 second weekly update about your real work (or studies, or a home project): progress, status, one issue with a suggested solution, and next week\'s focus. Finish with "That\'s all from me."',
      seconds: 90,
    },
    realLife: 'Use this four-part shape in your next real update, spoken or written.',
    reviewIds: ['en-w07-l5-p3', 'en-w01-l4-p2', 'en-w04-l5-p3'],
    english: {
      examples: [
        { weak: 'I did a lot of stuff this week, busy, busy.', better: 'This week, I edited three videos and updated the price list.', note: 'List concrete results.' },
        { weak: 'There is maybe a little problem, but, you know, maybe not.', better: 'One thing to flag is a delay on the drone footage. I suggest we use photos for now.', note: 'Flag calmly with a solution.' },
        { weak: 'Next week more things.', better: 'Next week, the focus is the launch event.', note: 'Name the focus.' },
      ],
      readAloud:
        "This week, / we published three videos / and replied to every comment. / The campaign is on track. / One thing to flag / is that the ad account needs a new payment card. / Next week, / the focus is the weekend open house. / That's all from me.",
      rewrite: {
        original: 'So, um, this week, like, it was busy, we did, you know, the videos and the stuff with the ads, and there is, like, a problem maybe with the card thing, and next week, um, more stuff.',
        sample: 'This week, we finished the videos and set up the ads. One thing to flag is a problem with the payment card. Next week, the focus is launching the campaign.',
      },
    },
  },
];
