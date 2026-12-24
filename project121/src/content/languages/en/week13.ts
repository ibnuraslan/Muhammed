import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 13 — Longer responses: PREP, prepared talks, spontaneous answers, recovering lost words. */
export const EN_WEEK_13: Lesson[] = [
  {
    ...META,
    id: 'en-w13-l1',
    week: 13,
    order: 61,
    level: 'upper-intermediate',
    topic: 'Longer responses',
    title: 'Point – Reason – Example – Point',
    objective: 'Structure an argument with PREP: point, reason, example, point again.',
    minutes: 14,
    prerequisites: ['en-w12-l5'],
    explanation:
      "PREP is a simple structure for any opinion or argument: state your Point, give a Reason, add an Example, then repeat the Point in different words. It keeps long answers focused and gives you a clear way to finish. You can use it in meetings, interviews, comments and videos — and it works in 30 seconds or two minutes.",
    vocab: [
      {
        id: 'en-w13-l1-p1',
        target: 'My point is (that) …',
        meaning: 'States the main point directly (P).',
        example: { target: 'My point is that we should answer every enquiry within an hour.', meaning: 'Point.' },
      },
      {
        id: 'en-w13-l1-p2',
        target: 'This is because …',
        meaning: 'Introduces the reason (R).',
        example: { target: 'This is because buyers often contact several agents at once.', meaning: 'Reason.' },
      },
      {
        id: 'en-w13-l1-p3',
        target: 'Take … for example.',
        meaning: 'Introduces a specific example (E).',
        example: { target: 'Take last week for example: we lost a lead after a slow reply.', meaning: 'Example.' },
      },
      {
        id: 'en-w13-l1-p4',
        target: "That's why I believe …",
        meaning: 'Repeats the point as a conclusion (P).',
        example: { target: "That's why I believe speed is our biggest advantage.", meaning: 'Concluding point.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w13-l1-q1',
        prompt: 'Match each PREP step to an example.',
        pairs: [
          { left: 'Point', right: 'We should film more neighbourhood videos.' },
          { left: 'Reason', right: 'This is because buyers want to know the area.' },
          { left: 'Example', right: 'Take our park video — it got the most messages this month.' },
          { left: 'Point again', right: "That's why I believe local content should be our focus." },
        ],
      },
      {
        kind: 'mcq',
        id: 'en-w13-l1-q2',
        prompt: 'Why repeat the point at the end?',
        options: ['To fill time', 'To give the listener a clear, memorable conclusion', 'Because you forgot it'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w13-l1-q3',
        prompt: 'Complete: "Take the spring campaign for ___."',
        answers: ['example', 'instance'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w13-l1-q4',
        prompt: 'Write a PREP answer to: "Should small businesses be on social media?"',
        modelAnswer: "My point is that most small businesses should have at least one active social media page. This is because many customers now check social media before visiting. Take a local café near my office for example: they post their daily specials and the queue is always longer on those days. That's why I believe even a simple page is worth the effort.",
      },
    ],
    speaking: {
      prompt: 'Answer with PREP for about two minutes: "Is it better to rent or to buy a home?" Make each part clear and pause between parts.',
      seconds: 120,
    },
    realLife: 'Use PREP the next time you share an opinion in a meeting or a comment.',
    reviewIds: ['en-w09-l2-p2', 'en-w09-l1-p1', 'en-w04-l1-p3'],
    english: {
      examples: [
        { weak: 'There are many reasons and also examples and so I think yes, maybe.', better: 'My point is yes. This is because… Take… for example. That\'s why I believe…', note: 'PREP gives every part a place.' },
        { weak: 'I think yes because yes.', better: 'I think yes. This is because younger buyers search online first.', note: 'A real reason.' },
        { weak: 'And… so… that\'s all, I guess.', better: "That's why I believe this is the right approach.", note: 'Return to the point to finish strongly.' },
      ],
      readAloud:
        "My point is / that every listing needs a video. / This is because / buyers decide quickly whether to visit. / Take the Oak Street flat for example: / the video brought in most of the viewings. / That's why I believe / video should be standard.",
      rewrite: {
        original: 'So, um, video is good, I think, because people, you know, they like it, and, like, we had one, the flat one, and it was good, so yeah, video.',
        sample: "Every listing should have a video. People decide faster when they can see the space. Our Oak Street video, for example, brought in most of the viewings. That's why video should be our standard.",
      },
    },
  },
  {
    ...META,
    id: 'en-w13-l2',
    week: 13,
    order: 62,
    level: 'upper-intermediate',
    topic: 'Longer responses',
    title: 'Preparing a two-minute talk',
    objective: 'Plan a two-minute talk with keyword notes and deliver it without reading.',
    minutes: 15,
    prerequisites: ['en-w13-l1'],
    explanation:
      "For a two-minute talk, write keywords, not full sentences. Three sections are enough: an opening, two or three points, and a closing. Practise from the keywords so the words come out naturally each time. If you lose your place, look at your notes, pause and continue — the audience will barely notice.",
    vocab: [
      {
        id: 'en-w13-l2-p1',
        target: "I'd like to share three thoughts on …",
        meaning: 'Opens a talk and announces its structure.',
        example: { target: "I'd like to share three thoughts on filming small apartments.", meaning: 'Structured opening.' },
      },
      {
        id: 'en-w13-l2-p2',
        target: 'My first point is …',
        meaning: 'Starts the first section.',
        example: { target: 'My first point is about light.', meaning: 'First section.' },
      },
      {
        id: 'en-w13-l2-p3',
        target: 'Moving on to my second point, …',
        meaning: 'Moves to the next section.',
        example: { target: 'Moving on to my second point, sound matters as much as the picture.', meaning: 'Next section.' },
      },
      {
        id: 'en-w13-l2-p4',
        target: 'Let me finish with …',
        meaning: 'Introduces the final point or closing thought.',
        example: { target: 'Let me finish with one simple tip.', meaning: 'Closing.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w13-l2-q1',
        prompt: 'What should your notes for a two-minute talk look like?',
        options: ['Every word written out', 'A few keywords for each section', 'No notes, ever'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w13-l2-q2',
        prompt: 'Complete: "Moving ___ to my second point, …"',
        answers: ['on'],
      },
      {
        kind: 'typed',
        id: 'en-w13-l2-q3',
        prompt: 'Complete: "Let me ___ with a short story."',
        answers: ['finish', 'end', 'close'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w13-l2-q4',
        prompt: 'Write keyword notes for a two-minute talk on "What makes a good property video?" (opening, three points, closing).',
        modelAnswer: 'Opening: three thoughts — good property video. Point 1: light — morning, windows, no harsh lamps. Point 2: story — start with the best room, walk naturally. Point 3: sound — quiet music, clear voice. Closing: one tip — watch it on your phone before posting.',
      },
    ],
    speaking: {
      prompt: 'Using your keyword notes, give a two-minute talk. Do not read full sentences. If you lose your place, pause, look at your notes, and continue calmly.',
      seconds: 120,
    },
    writing: 'Turn your keyword notes into a short script — then put the script away and speak only from the keywords.',
    realLife: 'Prepare keyword notes (not a script) for your next meeting contribution or video.',
    reviewIds: ['en-w11-l5-p1', 'en-w11-l4-p1', 'en-w04-l4-p3'],
    english: {
      examples: [
        { weak: '(reading a full script without looking up)', better: '(glancing at keywords, then speaking to the audience)', note: 'Keywords keep your speech natural.' },
        { weak: 'So I will talk about many things today, let\'s see what happens.', better: "I'd like to share three thoughts on this.", note: 'Announce your structure.' },
        { weak: 'Next, next, next…', better: 'Moving on to my second point…', note: 'Vary your transitions.' },
      ],
      readAloud:
        "I'd like to share three thoughts / on making better property videos. / My first point is about light. / Moving on to my second point: / tell a story, / don't just show rooms. / Let me finish with one tip: / always watch your video on a phone.",
      rewrite: {
        original: 'Okay so today, um, I want to talk about, like, videos, and there are, like, many things, the light and, you know, the sound and stuff, and the story thing, so, let\'s go.',
        sample: "Today I'd like to share three thoughts on property videos: light, sound and story.",
      },
    },
  },
  {
    ...META,
    id: 'en-w13-l3',
    week: 13,
    order: 63,
    level: 'upper-intermediate',
    topic: 'Longer responses',
    title: 'Spontaneous answers: buying time naturally',
    objective: 'Use natural phrases to gain thinking time before an unexpected answer.',
    minutes: 13,
    prerequisites: ['en-w13-l2'],
    explanation:
      "When a question surprises you, you need a few seconds to think. Instead of fillers, you can use a short, honest phrase that buys time and sounds thoughtful. Then answer with a simple structure, such as PREP or 'two ways to look at it'. Pausing after the phrase is completely fine.",
    vocab: [
      {
        id: 'en-w13-l3-p1',
        target: "That's an interesting question.",
        meaning: 'Acknowledges the question and buys a moment.',
        example: { target: "That's an interesting question. (pause) I'd say…", meaning: 'Buying time.' },
      },
      {
        id: 'en-w13-l3-p2',
        target: 'Let me think about how to put this.',
        meaning: 'Shows you are choosing your words carefully.',
        example: { target: "Let me think about how to put this. It's not about price — it's about trust.", meaning: 'Careful phrasing.' },
      },
      {
        id: 'en-w13-l3-p3',
        target: 'There are a couple of ways to look at it.',
        meaning: 'Buys time and gives you a two-part structure.',
        example: { target: 'There are a couple of ways to look at it. From the buyer\'s side… From the seller\'s side…', meaning: 'Two-part structure.' },
      },
      {
        id: 'en-w13-l3-p4',
        target: 'Off the top of my head, …',
        meaning: 'Signals a quick answer without preparation.',
        example: { target: "Off the top of my head, I'd say around twenty enquiries last week.", meaning: 'Quick estimate.' },
        register: 'informal',
      },
      {
        id: 'en-w13-l3-p5',
        target: "I haven't thought about that much, but …",
        meaning: 'Honest framing for an unfamiliar topic.',
        example: { target: "I haven't thought about that much, but my first reaction is yes.", meaning: 'Honest framing.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w13-l3-q1',
        prompt: 'Which response to a surprising question sounds most natural and calm?',
        options: [
          'Um, uh, like, um, you know, uh…',
          "That's an interesting question. (pause) There are a couple of ways to look at it.",
          'I cannot answer.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w13-l3-q2',
        prompt: 'Complete: "Off the ___ of my head, I\'d say next Tuesday."',
        answers: ['top'],
      },
      {
        kind: 'match',
        id: 'en-w13-l3-q3',
        prompt: 'Match each phrase to its effect.',
        pairs: [
          { left: "That's an interesting question.", right: 'Acknowledge and gain a moment' },
          { left: 'There are a couple of ways to look at it.', right: 'Create a two-part answer' },
          { left: 'Off the top of my head, …', right: 'Quick, unprepared estimate' },
          { left: "I haven't thought about that much, but …", right: 'Honest framing for a new topic' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w13-l3-q4',
        prompt: 'Answer spontaneously in writing (then aloud): "What would you change about your city?"',
        modelAnswer: "That's an interesting question. There are a couple of ways to look at it. For daily life, I'd improve public transport, because traffic takes so much time. For the community, I'd add more parks. Off the top of my head, transport would be my first choice.",
      },
    ],
    speaking: {
      prompt: 'Answer three unexpected questions, about 40 seconds each, starting each with a time-buying phrase: "What was the best decision you made this year?", "What would you do with an extra hour every day?", "What does a good manager do?"',
      seconds: 120,
    },
    realLife: 'Next time you are asked something unexpected, try "That\'s an interesting question" — then pause before answering.',
    reviewIds: ['en-w01-l3-p1', 'en-w13-l1-p1', 'en-w09-l1-p4'],
    english: {
      examples: [
        { weak: 'Uhhh… uhhh… I mean… like…', better: "Let me think about how to put this.", note: 'Honest thinking time.' },
        { weak: 'I don\'t know. Next question.', better: "I haven't thought about that much, but my first instinct is…", note: 'Give an honest first view.' },
        { weak: 'Many things, everything, all of it.', better: 'There are a couple of ways to look at it.', note: 'Creates structure while you think.' },
      ],
      readAloud:
        "That's an interesting question. / Let me think about how to put this. / (pause) / There are a couple of ways to look at it. / For buyers, / it's about trust. / For sellers, / it's about speed.",
      rewrite: {
        original: 'Oh, um, wow, okay, I mean, like, I don\'t know, maybe, um, you know, it depends, I guess, on, like, stuff?',
        sample: "That's an interesting question. I think it depends on two things: the budget and the timing.",
      },
    },
  },
  {
    ...META,
    id: 'en-w13-l4',
    week: 13,
    order: 64,
    level: 'upper-intermediate',
    topic: 'Longer responses',
    title: 'Recovering from a lost word',
    objective: 'Keep going calmly when a word does not come, using natural recovery phrases on purpose.',
    minutes: 14,
    prerequisites: ['en-w13-l3'],
    explanation:
      "Every speaker — native or not — sometimes loses a word. It is not a failure; it is part of normal speech. Instead of searching silently or stopping, you can describe the idea, use a simpler word, or rephrase the sentence. Phrases like 'What I mean is…' are helpful when you use them on purpose to recover, rather than as automatic fillers. Be patient with yourself: a calm recovery is a real speaking skill.",
    vocab: [
      {
        id: 'en-w13-l4-p1',
        target: 'Let me put that another way.',
        meaning: 'Restarts an idea with different words.',
        example: { target: 'The design is very… let me put that another way: it feels calm and simple.', meaning: 'Rephrasing.' },
      },
      {
        id: 'en-w13-l4-p2',
        target: 'What I mean is …',
        meaning: 'Clarifies an idea after an unclear start (use it intentionally, not as a habit).',
        example: { target: 'We need more… what I mean is, we need more videos that show daily life.', meaning: 'Clarifying.' },
      },
      {
        id: 'en-w13-l4-p3',
        target: "The word escapes me — it's like …",
        meaning: 'Admits a lost word and describes it instead.',
        example: { target: "We need a… the word escapes me — it's like a small tripod you hold in your hand.", meaning: 'Describing a lost word.' },
      },
      {
        id: 'en-w13-l4-p4',
        target: "It's a kind of … / It's what you use to …",
        meaning: 'Describes something by its category or purpose.',
        example: { target: "It's a kind of contract — it's what you sign before renting.", meaning: 'Describing by category or purpose.' },
      },
      {
        id: 'en-w13-l4-p5',
        target: 'In simple terms, …',
        meaning: 'Switches to easier words to make the point.',
        example: { target: 'In simple terms, the bank needs proof of your income.', meaning: 'Simplifying.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w13-l4-q1',
        prompt: "You can't remember the word 'gimbal'. What is a good recovery?",
        options: [
          'Stop talking and look embarrassed',
          "\"The word escapes me — it's the handheld tool that keeps the camera steady.\"",
          "\"Um, um, um, the, the, the…\" until it comes",
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w13-l4-q2',
        prompt: 'Complete: "Let me put that another ___."',
        answers: ['way'],
      },
      {
        kind: 'typed',
        id: 'en-w13-l4-q3',
        prompt: 'Complete: "It\'s what you ___ to measure a room." (describing a tape measure)',
        answers: ['use', 'need'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w13-l4-q4',
        prompt: "Describe these words without saying them, using 'It's a kind of…' or 'It's what you use to…': landlord, deposit, drone.",
        modelAnswer: "Landlord: It's the person who owns the flat and rents it to you. Deposit: It's a kind of payment you make at the start, and you usually get it back at the end. Drone: It's a small flying camera you use to film from the air.",
      },
    ],
    roleplay: [
      {
        id: 'en-w13-l4-n1',
        speaker: 'Client',
        target: 'So what do I need to bring to the bank meeting?',
        meaning: 'A client asks a practical question. Imagine the word "payslips" will not come to you.',
        choices: [
          {
            text: "You'll need your ID and your… the word escapes me — it's the monthly document from your employer that shows your salary.",
            meaning: 'Describes the lost word calmly.',
            next: 'en-w13-l4-n2',
            ok: true,
            feedback: 'A calm description works perfectly. The client understands you.',
          },
          {
            text: "You'll need your ID and your… sorry… sorry… I'm so bad at English… sorry…",
            meaning: 'Apologises repeatedly and stops.',
            next: 'en-w13-l4-n2',
            ok: false,
            feedback: 'Be kind to yourself. Describing the word is a skill, not a failure — try "The word escapes me — it\'s like…".',
          },
        ],
      },
      {
        id: 'en-w13-l4-n2',
        speaker: 'Client',
        target: 'Oh, payslips? How many?',
        meaning: 'The client offers the word.',
        choices: [
          {
            text: 'Yes, payslips — thank you. Usually the last three months, but the bank will confirm.',
            meaning: 'Accepts the word naturally and continues.',
            next: 'en-w13-l4-n3',
            ok: true,
            feedback: 'Natural: take the word, thank them, keep going.',
          },
          {
            text: 'Yes, yes, that, um, the thing, the papers, the things, yes.',
            meaning: 'Does not use the word offered.',
            next: 'en-w13-l4-n3',
            ok: false,
            feedback: 'When someone offers the word, simply use it and continue.',
          },
        ],
      },
      {
        id: 'en-w13-l4-n3',
        speaker: 'Client',
        target: "And what's a 'mortgage in principle'? The bank mentioned it.",
        meaning: 'The client asks about a technical term.',
        choices: [
          {
            text: "In simple terms, it's a letter from the bank saying how much they would probably lend you. It helps sellers take your offer seriously.",
            meaning: 'Explains a term simply.',
            next: 'en-w13-l4-n4',
            ok: true,
            feedback: '"In simple terms" turns jargon into clear language.',
          },
          {
            text: "It is a, like, financial, you know, principle, of the mortgage, basically, the thing.",
            meaning: 'Vague and circular.',
            next: 'en-w13-l4-n4',
            ok: false,
            feedback: 'Use "In simple terms…" and describe what it does.',
          },
        ],
      },
      {
        id: 'en-w13-l4-n4',
        speaker: 'Client',
        target: 'That makes it much clearer. Thanks!',
        meaning: 'The client is satisfied.',
        choices: [
          {
            text: "You're welcome. I'll send you a short checklist so you have everything in one place.",
            meaning: 'Warm close with a helpful next step.',
            next: null,
            ok: true,
            feedback: 'Excellent — clear and helpful, even after a lost word.',
          },
          {
            text: 'Sorry again for my bad English.',
            meaning: 'Unnecessary apology.',
            next: null,
            ok: false,
            feedback: 'No apology needed — you communicated clearly! Finish with a helpful next step.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Explain your job or a hobby for two minutes. Deliberately avoid three key words (pick them before you start) and describe them instead using the recovery phrases. Notice that the message still gets through.',
      seconds: 120,
    },
    realLife: 'The next time a word does not come, try describing it instead of stopping. Notice how quickly the conversation continues.',
    reviewIds: ['en-w01-l3-p4', 'en-w10-l4-p2', 'en-w13-l3-p2'],
    english: {
      examples: [
        { weak: 'We need the, the, the… (long silent search)', better: "We need the… the word escapes me — it's like a light stand.", note: 'Describe and keep going.' },
        { weak: "Sorry, sorry, my English is terrible.", better: 'Let me put that another way.', note: 'A neutral recovery — no self-criticism needed.' },
        { weak: 'It is, like, you know, basically, the thing, stuff.', better: "It's what you use to keep the camera steady.", note: 'Describe the purpose.' },
        { weak: 'The escrow… the… forget it.', better: 'In simple terms, a neutral company holds the money until the sale is complete.', note: 'Simplify instead of giving up.' },
      ],
      readAloud:
        "For the shoot, / we'll need the… / the word escapes me — / it's like a small stand / that holds the phone steady. / Let me put that another way: / we need something to keep the shots smooth.",
      rewrite: {
        original: 'And then you need the, um, the, the, sorry, the… I forgot… the paper thing, sorry, my English, the, um, never mind.',
        sample: "Then you need the… it's the document that proves you own the property. The title deed — that's the word.",
      },
      selfReview: ['When a word did not come, did I describe it instead of stopping?', 'Was I patient and kind with myself?'],
    },
  },
  {
    ...META,
    id: 'en-w13-l5',
    week: 13,
    order: 65,
    level: 'upper-intermediate',
    topic: 'Longer responses',
    title: 'Two-minute spontaneous answer drill',
    objective: 'Combine time-buying phrases, structure and recovery to speak for two minutes without preparation.',
    minutes: 15,
    prerequisites: ['en-w13-l4'],
    explanation:
      "This drill brings the week together. You will answer questions you have not prepared, for up to two minutes each. Use a time-buying phrase, choose a structure (PREP, two ways to look at it, or short answer + longer answer), recover calmly if a word goes missing, and finish with a clear final sentence. The goal is not perfection — it is to keep going with clarity.",
    vocab: [
      {
        id: 'en-w13-l5-p1',
        target: "The short answer is … The longer answer is …",
        meaning: 'Gives a direct answer first, then the detail.',
        example: { target: 'The short answer is yes. The longer answer is yes, but only with a clear budget.', meaning: 'Two-level answer.' },
      },
      {
        id: 'en-w13-l5-p2',
        target: "If I had to choose, I'd …",
        meaning: 'Commits to an answer when there are many possibilities.',
        example: { target: "If I had to choose, I'd pick the coastal neighbourhood.", meaning: 'Committing.' },
      },
      {
        id: 'en-w13-l5-p3',
        target: 'Coming back to the question, …',
        meaning: 'Returns to the main question after a detail or example.',
        example: { target: 'Coming back to the question, I think consistency matters most.', meaning: 'Returning to focus.' },
      },
      {
        id: 'en-w13-l5-p4',
        target: 'So, in a word, …',
        meaning: 'Ends a long answer with a very short conclusion.',
        example: { target: 'So, in a word: patience.', meaning: 'Very short conclusion.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w13-l5-q1',
        prompt: 'You realise you have drifted away from the question. Which phrase helps?',
        options: ['Coming back to the question, …', 'And also another thing …', 'Anyway, whatever …'],
        answerIndex: 0,
      },
      {
        kind: 'typed',
        id: 'en-w13-l5-q2',
        prompt: 'Complete: "If I had to ___, I\'d say video."',
        answers: ['choose', 'pick'],
      },
      {
        kind: 'typed',
        id: 'en-w13-l5-q3',
        prompt: 'Complete: "So, in a ___: consistency."',
        answers: ['word'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w13-l5-q4',
        prompt: 'Write the skeleton (one line per part) of a spontaneous answer to: "What advice would you give someone starting a career in marketing?"',
        modelAnswer: "Time-buyer: That's a great question. Short answer: learn by doing. Longer answer: start a small page, test ideas, learn from numbers. Example: my first page about local cafés taught me more than any course. Back to the question: practise early. In a word: experiment.",
      },
    ],
    speaking: {
      prompt: 'Choose one question at random and speak for two minutes with no preparation: (1) What makes a place feel like home? (2) What skill would you like to master and why? (3) How has social media changed the way people buy homes? Use a time-buyer, a structure and a clear final sentence.',
      seconds: 120,
    },
    realLife: 'Ask a friend or family member to give you one random question this week and answer for one to two minutes.',
    reviewIds: ['en-w13-l3-p3', 'en-w13-l4-p1', 'en-w13-l1-p4', 'en-w06-l2-p4'],
    english: {
      examples: [
        { weak: 'I don\'t know… many things… so… yeah.', better: 'The short answer is curiosity. The longer answer is…', note: 'Commit to a short answer first.' },
        { weak: '…and then my cousin, he also, and his friend, and the car…', better: 'Coming back to the question, the main lesson was patience.', note: 'Return to the point.' },
        { weak: 'So that is my answer, I think, maybe, or not.', better: 'So, in a word: consistency.', note: 'A firm, memorable ending.' },
      ],
      readAloud:
        "That's a great question. / The short answer is: / people, not walls. / The longer answer is / that a home feels right / when you know your neighbours / and your daily routine is easy. / So, in a word: / belonging.",
      rewrite: {
        original: 'Um, what makes home, like, home, I mean, you know, it is, like, a feeling, and family and stuff, and, um, the place, things like that, so, yeah, home.',
        sample: "For me, home is about people more than the building. It's where my family is and where my daily routine feels easy. In a word: belonging.",
      },
    },
  },
];
