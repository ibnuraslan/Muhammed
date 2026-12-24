import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 15 — Public speaking: hooks, signposting, Q&A, speaking on camera, three-minute talk. */
export const EN_WEEK_15: Lesson[] = [
  {
    ...META,
    id: 'en-w15-l1',
    week: 15,
    order: 71,
    level: 'upper-intermediate',
    topic: 'Public speaking',
    title: 'Opening a talk with a hook',
    objective: 'Start a talk or video with a question, story or image that earns attention.',
    minutes: 13,
    prerequisites: ['en-w14-l5'],
    explanation:
      "The first 15 seconds of a talk decide whether people listen. Instead of 'Hello, my name is… today I will talk about…', try a hook: a question, a very short story or a vivid picture. Then introduce yourself and your topic. Deliver the hook slowly, then pause — the pause gives it power.",
    vocab: [
      {
        id: 'en-w15-l1-p1',
        target: 'Have you ever wondered …?',
        meaning: 'Opens with a curiosity question.',
        example: { target: 'Have you ever wondered why some homes sell in a week and others take a year?', meaning: 'Question hook.' },
      },
      {
        id: 'en-w15-l1-p2',
        target: 'Let me start with a quick story.',
        meaning: 'Signals a short story opening.',
        example: { target: 'Let me start with a quick story about my first open house.', meaning: 'Story hook.' },
      },
      {
        id: 'en-w15-l1-p3',
        target: "Here's a question for you: …",
        meaning: 'Directly engages the audience.',
        example: { target: "Here's a question for you: what's the first thing you notice in a new room?", meaning: 'Direct question.' },
      },
      {
        id: 'en-w15-l1-p4',
        target: 'Imagine …',
        meaning: 'Asks listeners to picture a scene.',
        example: { target: 'Imagine walking into a flat where the light follows you from room to room.', meaning: 'Image hook.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w15-l1-q1',
        prompt: 'Which opening is most engaging?',
        options: [
          'Hello. My name is Sami. Today I will talk about marketing. Okay. Let\'s start.',
          'Have you ever wondered why you remember some adverts for years? (pause) My name is Sami, and today we\'ll look at why.',
          'Sorry, I\'m nervous, this won\'t be very good.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w15-l1-q2',
        prompt: 'Complete: "Have you ever ___ what makes a video go viral?"',
        answers: ['wondered', 'asked yourself', 'thought about'],
      },
      {
        kind: 'match',
        id: 'en-w15-l1-q3',
        prompt: 'Match the hook type to an example.',
        pairs: [
          { left: 'Curiosity question', right: 'Have you ever wondered why buyers leave viewings early?' },
          { left: 'Story', right: 'Let me start with a quick story from last summer.' },
          { left: 'Direct question', right: "Here's a question for you: how long do you watch a video before scrolling?" },
          { left: 'Image', right: 'Imagine waking up to the sound of the sea.' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w15-l1-q4',
        prompt: 'Write three different hooks for a short talk called "Why neighbourhood matters more than square metres".',
        modelAnswer: "1) Have you ever wondered why people pay more for a smaller flat in the right area? 2) Let me start with a quick story about a family who turned down a bigger house. 3) Imagine stepping out of your front door and having everything you need within ten minutes.",
      },
    ],
    speaking: {
      prompt: 'Deliver three different hooks for the same topic, then choose one and continue for another minute introducing yourself and the topic. Slow down for the hook and pause after it.',
      seconds: 90,
    },
    realLife: 'Start your next video, voice note or presentation with a hook instead of "Hi, today I will talk about…".',
    reviewIds: ['en-w08-l2-p4', 'en-w05-l2-p4', 'en-w11-l4-p1'],
    english: {
      examples: [
        { weak: 'Hi, my name is… and, um, today, the topic is…', better: 'Have you ever wondered what buyers notice first? (pause) I\'m Rami, and that\'s today\'s topic.', note: 'Hook first, introduction second.' },
        { weak: 'There is a story, maybe, it was, like…', better: 'Let me start with a quick story.', note: 'Announce the story clearly.' },
        { weak: 'Think about a house, okay, a nice house.', better: 'Imagine a kitchen full of morning light.', note: 'Make the picture vivid.' },
      ],
      readAloud:
        "Have you ever wondered / why some homes sell in a week / and others wait for months? / (pause) / I'm Sara, / and for the next five minutes, / we'll look at the answer: / the story behind the walls.",
      rewrite: {
        original: 'Hello everyone, um, my name is, okay, so today I will talk about, like, houses and marketing and stuff, so let\'s start, okay.',
        sample: "Have you ever wondered why some houses sell faster than others? I'm going to share what I've learned from marketing homes.",
      },
    },
  },
  {
    ...META,
    id: 'en-w15-l2',
    week: 15,
    order: 72,
    level: 'upper-intermediate',
    topic: 'Public speaking',
    title: 'Signposting a talk',
    objective: 'Guide an audience through a talk with a preview, mini-summaries and a highlighted key point.',
    minutes: 13,
    prerequisites: ['en-w15-l1'],
    explanation:
      "In writing, readers can look back; listeners cannot. Signposts help: preview the structure at the start, give mini-summaries ('So far, we've looked at…'), and mark the most important idea ('This is the key point'). Signposting also helps you — it is a built-in map that reduces the chance of getting lost.",
    vocab: [
      {
        id: 'en-w15-l2-p1',
        target: "I've divided this talk into … parts.",
        meaning: 'Previews the structure.',
        example: { target: "I've divided this talk into three parts.", meaning: 'Preview.' },
      },
      {
        id: 'en-w15-l2-p2',
        target: "First, I'll …, then …, and finally …",
        meaning: 'Lists the sections in advance.',
        example: { target: "First, I'll show the results, then explain why, and finally suggest next steps.", meaning: 'Roadmap.' },
      },
      {
        id: 'en-w15-l2-p3',
        target: "So far, we've looked at …",
        meaning: 'Gives a mini-summary mid-talk.',
        example: { target: "So far, we've looked at what worked. Now let's look at what didn't.", meaning: 'Mini-summary.' },
      },
      {
        id: 'en-w15-l2-p4',
        target: 'This is the key point: …',
        meaning: 'Highlights the most important idea.',
        example: { target: 'This is the key point: people buy the lifestyle, not just the property.', meaning: 'Emphasis.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w15-l2-q1',
        prompt: 'Why give a mini-summary in the middle of a talk?',
        options: ['To fill time', 'To help listeners remember and to show where you are', 'Because you forgot the next part'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w15-l2-q2',
        prompt: 'Complete: "So ___, we\'ve looked at the problem."',
        answers: ['far'],
      },
      {
        kind: 'typed',
        id: 'en-w15-l2-q3',
        prompt: 'Complete: "I\'ve ___ this talk into two parts."',
        answers: ['divided', 'split', 'organised', 'organized'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w15-l2-q4',
        prompt: 'Write the signposts (only) for a three-part talk on a topic you know.',
        modelAnswer: "I've divided this talk into three parts. First, I'll explain why video matters, then show three examples, and finally share a simple plan. … So far, we've looked at why video matters. … This is the key point: one clear message per video. … Let me sum up.",
      },
    ],
    speaking: {
      prompt: 'Give a two-minute talk with a preview, a mini-summary halfway through and one highlighted key point. Topic idea: "Three lessons from my work this year."',
      seconds: 120,
    },
    realLife: 'In your next long explanation, preview the structure first: "There are three parts to this…".',
    reviewIds: ['en-w11-l5-p2', 'en-w13-l2-p2', 'en-w04-l4-p4'],
    english: {
      examples: [
        { weak: 'So I will talk about many things, and we will see.', better: "I've divided this talk into three parts.", note: 'Give the audience a map.' },
        { weak: '(goes straight from point 2 to point 3 without a pause)', better: "So far, we've looked at the problem. Now, the solution.", note: 'Mini-summaries mark progress.' },
        { weak: 'And also this is, like, important, kind of.', better: 'This is the key point: …', note: 'Highlight what matters most.' },
      ],
      readAloud:
        "I've divided this talk into three parts. / First, I'll share the problem, / then the solution, / and finally the results. / … / So far, / we've looked at the problem. / This is the key point: / buyers want to imagine their life there.",
      rewrite: {
        original: 'Okay, so, there are, like, things I will say, first something, then, um, other things, and at the end, you know, the important stuff.',
        sample: "This talk has three parts: the challenge, our approach and the results. I'll finish with the key lesson.",
      },
    },
  },
  {
    ...META,
    id: 'en-w15-l3',
    week: 15,
    order: 73,
    level: 'upper-intermediate',
    topic: 'Public speaking',
    title: 'Handling questions from an audience',
    objective: 'Answer audience questions calmly, including difficult or off-topic ones.',
    minutes: 14,
    prerequisites: ['en-w15-l2'],
    explanation:
      "Q&A can feel unpredictable, but a simple routine helps: thank the person, check the question if needed, answer briefly, and confirm. If you do not know, say so and offer to follow up. If a question is off-topic, acknowledge it and offer to discuss later. Short answers are better than long ones in Q&A.",
    vocab: [
      {
        id: 'en-w15-l3-p1',
        target: 'Thanks for the question.',
        meaning: 'A neutral, polite start to any answer.',
        example: { target: 'Thanks for the question. Yes, we tested both formats.', meaning: 'Starting an answer.' },
      },
      {
        id: 'en-w15-l3-p2',
        target: "If I understand correctly, you're asking …",
        meaning: 'Checks a complex question before answering.',
        example: { target: "If I understand correctly, you're asking whether this works for rentals too?", meaning: 'Checking.' },
      },
      {
        id: 'en-w15-l3-p3',
        target: "I don't have that information with me, but I'll follow up.",
        meaning: 'Honest response when you lack data.',
        example: { target: "I don't have that information with me, but I'll follow up by email.", meaning: 'Honest follow-up.' },
      },
      {
        id: 'en-w15-l3-p4',
        target: "That's slightly outside today's topic, but I'm happy to discuss it afterwards.",
        meaning: 'Redirects an off-topic question politely.',
        example: { target: "That's slightly outside today's topic, but I'm happy to discuss it afterwards.", meaning: 'Redirecting.' },
      },
      {
        id: 'en-w15-l3-p5',
        target: 'Does that answer your question?',
        meaning: 'Confirms the answer was useful.',
        example: { target: 'We post three times a week. Does that answer your question?', meaning: 'Confirming.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w15-l3-q1',
        prompt: 'Someone asks for a number you do not have. Best response?',
        options: ['Invent a number.', "I don't have that information with me, but I'll follow up.", 'Ignore the question.'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w15-l3-q2',
        prompt: 'Complete: "Does that ___ your question?"',
        answers: ['answer'],
      },
      {
        kind: 'typed',
        id: 'en-w15-l3-q3',
        prompt: 'Complete: "That\'s slightly ___ today\'s topic."',
        answers: ['outside', 'beyond', 'off'],
      },
    ],
    roleplay: [
      {
        id: 'en-w15-l3-n1',
        speaker: 'Audience member',
        target: 'Great talk. Do these video tips work for small budgets too?',
        meaning: 'A friendly question.',
        choices: [
          {
            text: 'Thanks for the question. Yes — most of these tips only need a phone and natural light.',
            meaning: 'Thanks + short, direct answer.',
            next: 'en-w15-l3-n2',
            ok: true,
            feedback: 'Short and direct — ideal for Q&A.',
          },
          {
            text: 'Well, it is a complicated question, there are many factors, let me explain everything from the start…',
            meaning: 'Too long.',
            next: 'en-w15-l3-n2',
            ok: false,
            feedback: 'Keep Q&A answers short. Start with the direct answer.',
          },
        ],
      },
      {
        id: 'en-w15-l3-n2',
        speaker: 'Audience member',
        target: 'What was the exact cost per lead in your spring campaign compared with last year, broken down by platform?',
        meaning: 'A detailed question you cannot answer from memory.',
        choices: [
          {
            text: "That's a detailed question. I don't have that breakdown with me, but I'll follow up by email if you leave me your address.",
            meaning: 'Honest and helpful.',
            next: 'en-w15-l3-n3',
            ok: true,
            feedback: 'Honesty plus a follow-up keeps your credibility.',
          },
          {
            text: 'Um, it was about… two… or twenty… something like that.',
            meaning: 'Guessing.',
            next: 'en-w15-l3-n3',
            ok: false,
            feedback: 'Never guess figures. Offer to follow up.',
          },
        ],
      },
      {
        id: 'en-w15-l3-n3',
        speaker: 'Audience member',
        target: 'And what do you think about interest rates next year?',
        meaning: 'An off-topic question.',
        choices: [
          {
            text: "That's slightly outside today's topic, but I'm happy to chat about it afterwards.",
            meaning: 'Polite redirection.',
            next: 'en-w15-l3-n4',
            ok: true,
            feedback: 'You stayed on topic without dismissing the person.',
          },
          {
            text: 'Rates will definitely fall by half. I am sure.',
            meaning: 'Confident prediction outside your expertise.',
            next: 'en-w15-l3-n4',
            ok: false,
            feedback: 'Avoid predictions outside your expertise. Redirect politely.',
          },
        ],
      },
      {
        id: 'en-w15-l3-n4',
        speaker: 'Host',
        target: "We have time for one more. … Actually, it seems that's all. Any final words?",
        meaning: 'The host invites a closing.',
        choices: [
          {
            text: "Just thank you all for the great questions. The key point to remember: one clear message per video. Enjoy the rest of the day!",
            meaning: 'Thanks and repeats the key point.',
            next: null,
            ok: true,
            feedback: 'Ending with your key message makes it memorable.',
          },
          {
            text: 'Um, no, okay, that\'s it, I guess.',
            meaning: 'Weak ending.',
            next: null,
            ok: false,
            feedback: 'Use the last moment to thank people and repeat your key message.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Imagine you just gave a talk about your work. Answer four audience questions aloud (about 30 seconds each): one easy, one you need to check, one you cannot answer, one off-topic.',
      seconds: 120,
    },
    realLife: 'In your next meeting, if you are asked something you cannot answer, use "I don\'t have that information with me, but I\'ll follow up."',
    reviewIds: ['en-w10-l2-p3', 'en-w07-l4-p2', 'en-w11-l4-p5'],
    english: {
      examples: [
        { weak: 'Good question, good question, very good question…', better: 'Thanks for the question.', note: 'Once is enough.' },
        { weak: 'I think it was maybe fifty percent, roughly, I\'m guessing.', better: "I don't have that figure with me, but I'll send it to you.", note: 'Honest beats guessing.' },
        { weak: '(long answer to an off-topic question)', better: "That's slightly outside today's topic, but let's talk afterwards.", note: 'Protect your time and focus.' },
      ],
      readAloud:
        "Thanks for the question. / If I understand correctly, / you're asking whether this works for rentals. / The short answer is yes. / … / That's slightly outside today's topic, / but I'm happy to discuss it afterwards.",
      rewrite: {
        original: 'Oh, um, the question, yes, okay, so, like, I think the numbers were, um, you know, good, maybe, I don\'t remember, sorry, it is, um, something.',
        sample: "Thanks for the question. I don't have the exact numbers with me, but I'll send them to you after the session.",
      },
    },
  },
  {
    ...META,
    id: 'en-w15-l4',
    week: 15,
    order: 74,
    level: 'upper-intermediate',
    topic: 'Video channel',
    title: 'Speaking on camera with confidence',
    objective: 'Deliver a short video naturally: talk to one viewer, use pauses, and keep a clear structure.',
    minutes: 15,
    prerequisites: ['en-w15-l3'],
    explanation:
      "On camera, imagine you are talking to one friend, not a crowd. Look at the lens, speak slightly slower than usual, and let pauses happen — they can be edited if you want, but they often look confident. Use the hook → value → call-to-action structure. If you stumble, pause, breathe and continue; many creators simply keep the moment in because it feels human.",
    vocab: [
      {
        id: 'en-w15-l4-p1',
        target: "Hi, I'm … and today …",
        meaning: 'A quick on-camera introduction after the hook.',
        example: { target: "Hi, I'm Lina, and today we're touring a garden flat in the old town.", meaning: 'Introduction.' },
      },
      {
        id: 'en-w15-l4-p2',
        target: 'Let me show you …',
        meaning: 'Moves the viewer to the next thing on screen.',
        example: { target: 'Let me show you the best part — the terrace.', meaning: 'On-screen transition.' },
      },
      {
        id: 'en-w15-l4-p3',
        target: 'Let me know in the comments …',
        meaning: 'Invites viewer interaction.',
        example: { target: 'Let me know in the comments which room you liked most.', meaning: 'Engagement.' },
      },
      {
        id: 'en-w15-l4-p4',
        target: 'See you in the next one.',
        meaning: 'A friendly, common closing line for videos.',
        example: { target: 'Thanks for watching. See you in the next one.', meaning: 'Closing.' },
        register: 'informal',
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w15-l4-q1',
        prompt: 'Who should you imagine you are talking to on camera?',
        options: ['A huge crowd', 'One friend', 'A strict examiner'],
        answerIndex: 1,
      },
      {
        kind: 'mcq',
        id: 'en-w15-l4-q2',
        prompt: 'You stumble over a word while recording. What is a good approach?',
        options: [
          'Pause, breathe and say the sentence again calmly',
          'Stop recording forever',
          'Speed up so nobody notices',
        ],
        answerIndex: 0,
      },
      {
        kind: 'typed',
        id: 'en-w15-l4-q3',
        prompt: 'Complete: "Let me ___ you the kitchen."',
        answers: ['show'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w15-l4-q4',
        prompt: 'Write a 60-second video script for your channel with a hook, introduction, two value points, an interaction question and a closing.',
        modelAnswer: "Hook: Small flat, big ideas — here are two tricks to make it feel bigger. Intro: Hi, I'm Adam, and today we're in a 45-square-metre studio. Value 1: Let me show you the mirror wall — it doubles the light. Value 2: Next, furniture on legs — seeing the floor makes the room feel larger. Interaction: Let me know in the comments which trick you'd try. Close: Thanks for watching. See you in the next one.",
      },
    ],
    speaking: {
      prompt: 'Record (privately, optional) or perform your 60-second script while looking at your phone camera. Smile at the start, pause after the hook, and slow down slightly. Watch it back once and note one thing you did well.',
      seconds: 90,
    },
    writing: 'Write a list of three things you did well on camera and one thing to try next time.',
    realLife: 'If you publish videos, try recording your next one in a single relaxed take and keep small natural pauses.',
    reviewIds: ['en-w08-l3-p1', 'en-w08-l3-p4', 'en-w15-l1-p4'],
    english: {
      examples: [
        { weak: 'Hello everyone, all viewers, all people out there…', better: "Hi, I'm Lina, and today I'll show you…", note: 'Talk to one viewer.' },
        { weak: '(rushing through the tour to finish quickly)', better: 'Let me show you the terrace. (pause) This is where you\'ll spend summer evenings.', note: 'Slow down and let images breathe.' },
        { weak: 'Like, comment, share, subscribe, follow, message…', better: 'Let me know in the comments which room you liked most.', note: 'One clear interaction.' },
      ],
      readAloud:
        "Want your small flat to feel bigger? / (pause) / Hi, I'm Omar, / and today I'll show you two simple tricks. / Let me show you the first one: / a large mirror opposite the window. / Let me know in the comments / which trick you'd try. / See you in the next one.",
      rewrite: {
        original: 'Hey guys, so, um, welcome, like, today I will, you know, show the apartment, and it is, um, nice, so let\'s, like, go and see stuff, okay, here.',
        sample: "Hi, I'm Sami, and today I'll show you a bright two-bedroom apartment. Let's start with the living room.",
      },
      selfReview: ['Did I look at the lens most of the time?', 'Did I let at least one pause happen naturally?'],
    },
  },
  {
    ...META,
    id: 'en-w15-l5',
    week: 15,
    order: 75,
    level: 'upper-intermediate',
    topic: 'Public speaking',
    title: 'Three-minute talk drill',
    objective: 'Prepare and deliver a three-minute talk with a hook, signposts, an example and a memorable close.',
    minutes: 15,
    prerequisites: ['en-w15-l4'],
    explanation:
      "This is the longest speaking task so far. Plan it with keywords: hook, preview, two or three points with one example, a key point, and a closing line. Three minutes feels long, but with structure it passes quickly. Breathe before you start, speak at a relaxed pace, and remember that a pause is always better than rushing.",
    vocab: [
      {
        id: 'en-w15-l5-p1',
        target: 'The bottom line is …',
        meaning: 'States the essential conclusion.',
        example: { target: 'The bottom line is: show real life, not just rooms.', meaning: 'Essential conclusion.' },
        register: 'informal',
      },
      {
        id: 'en-w15-l5-p2',
        target: "Here's what I'd like you to remember: …",
        meaning: 'Highlights the takeaway before ending.',
        example: { target: "Here's what I'd like you to remember: clarity beats cleverness.", meaning: 'Takeaway.' },
      },
      {
        id: 'en-w15-l5-p3',
        target: 'To bring it all together, …',
        meaning: 'Introduces the final summary.',
        example: { target: 'To bring it all together, light, story and sound make a great video.', meaning: 'Summary.' },
      },
      {
        id: 'en-w15-l5-p4',
        target: 'Thank you for listening.',
        meaning: 'A simple, warm final line.',
        example: { target: 'Thank you for listening.', meaning: 'Final line.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w15-l5-q1',
        prompt: 'What is the best preparation for a three-minute talk?',
        options: ['Memorise every word', 'Keyword notes for each section and two practice runs', 'No preparation at all'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w15-l5-q2',
        prompt: 'Complete: "The bottom ___ is that trust sells."',
        answers: ['line'],
      },
      {
        kind: 'typed',
        id: 'en-w15-l5-q3',
        prompt: 'Complete: "To bring it all ___, …"',
        answers: ['together'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w15-l5-q4',
        prompt: 'Write keyword notes for a three-minute talk on "What I have learned about communicating clearly".',
        modelAnswer: "Hook: 'Have you ever finished a sentence and thought: what did I just say?' Preview: three lessons. 1) Short sentences — example: meeting update. 2) Pauses instead of fillers — example: client call. 3) Structure — PREP, stories. Key point: clarity is a skill, not a talent. Close: 'Here's what I'd like you to remember…' Thank you for listening.",
      },
    ],
    speaking: {
      prompt: 'Deliver your three-minute talk from keyword notes. Include a hook, a preview, at least two points with an example, a key point and a memorable closing. If you lose a word, recover calmly and continue.',
      seconds: 180,
    },
    realLife: 'Offer to give a short talk or update at work, or record a three-minute video for your channel (only if you want to share it).',
    reviewIds: ['en-w15-l1-p1', 'en-w15-l2-p3', 'en-w13-l4-p2', 'en-w11-l4-p3'],
    english: {
      examples: [
        { weak: 'And yeah, so, that is all, finished, thank you, I think.', better: "Here's what I'd like you to remember: one message per video. Thank you for listening.", note: 'Takeaway, then thanks.' },
        { weak: '(speaking faster and faster to finish on time)', better: '(steady pace, short pause between sections)', note: 'Pace is part of clarity.' },
        { weak: 'So many things to say, I will say all.', better: 'Three points, one example each.', note: 'Choose less, explain better.' },
      ],
      readAloud:
        "To bring it all together: / short sentences, / comfortable pauses, / and a clear structure. / The bottom line is / that clarity is a skill / you can practise every day. / Here's what I'd like you to remember: / say less, / and say it well. / Thank you for listening.",
      rewrite: {
        original: 'So, at the end, um, I want to say, like, that communication is, you know, important, and, um, stuff like pauses and things help, I think, so yeah, thanks.',
        sample: "To finish, here's what I'd like you to remember: clear communication comes from short sentences, calm pauses and a simple structure. Thank you for listening.",
      },
    },
  },
];
