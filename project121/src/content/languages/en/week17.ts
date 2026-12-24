import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 17 — Repeat the baseline, self-assess progress, final showcase and a continuation plan. */
export const EN_WEEK_17: Lesson[] = [
  {
    ...META,
    id: 'en-w17-l1',
    week: 17,
    order: 81,
    level: 'upper-intermediate',
    topic: 'Final review',
    title: 'Introduce yourself again',
    objective: 'Repeat the week 1 baseline self-introduction (30–60 seconds) so you can compare.',
    minutes: 12,
    prerequisites: ['en-w16-l5'],
    explanation:
      "In week 1 you introduced yourself as a snapshot of where you started. Today you will answer exactly the same prompt. Do not over-prepare — speak naturally, as you did then. You are welcome to use phrases you have learned since, but there is no 'correct' version. Over the next two lessons you will compare the two, kindly and honestly.",
    vocab: [
      {
        id: 'en-w17-l1-p1',
        target: "Over the past few months, I've …",
        meaning: 'Describes recent progress or activity.',
        example: { target: "Over the past few months, I've been building a new video series.", meaning: 'Recent progress.' },
      },
      {
        id: 'en-w17-l1-p2',
        target: "I've been working on …",
        meaning: 'Describes an ongoing effort.',
        example: { target: "I've been working on speaking more calmly in meetings.", meaning: 'Ongoing effort.' },
      },
      {
        id: 'en-w17-l1-p3',
        target: "Something I'm proud of is …",
        meaning: 'Shares an achievement modestly.',
        example: { target: "Something I'm proud of is the neighbourhood series we launched.", meaning: 'Achievement.' },
      },
      {
        id: 'en-w17-l1-p4',
        target: "Next, I'd like to …",
        meaning: 'States a future goal simply.',
        example: { target: "Next, I'd like to start presenting at industry events.", meaning: 'Next goal.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w17-l1-q1',
        prompt: 'How should you approach today\'s baseline repeat?',
        options: [
          'Memorise a perfect script for hours',
          'Speak naturally with the same prompt as week 1',
          'Skip it if you feel nervous — you can never do it later',
        ],
        answerIndex: 1,
        explanation: 'A natural answer gives you a fair comparison. You can always repeat it on another day.',
      },
      {
        kind: 'typed',
        id: 'en-w17-l1-q2',
        prompt: 'Complete: "Over the ___ few months, I\'ve started a new project."',
        answers: ['past', 'last'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w17-l1-q3',
        prompt: 'After speaking, write down your introduction from memory (as closely as you can).',
        modelAnswer: "My name is Adam, and I work in digital marketing for a property developer. These days, I'm focused on a video series about the neighbourhoods we build in. Outside work, I enjoy football and cooking for friends. One thing I'd like to improve is presenting to larger groups. That's a little about me.",
      },
    ],
    speaking: {
      prompt:
        'Baseline repeat: introduce yourself for 30–60 seconds. Say your name, your work, what you are focused on now, something you enjoy, and one thing you would like to improve. Recording is optional and stays private on your device. Do not rehearse it many times — today\'s natural version is the point.',
      seconds: 60,
    },
    writing:
      'Write three honest notes, as in week 1: what felt easy, what felt harder, and any filler words you noticed. Put them next to your week 1 notes.',
    realLife: 'Find your week 1 notes (and recording, if you made one). Keep them ready for the next lesson — do not judge them yet.',
    reviewIds: ['en-w01-l1-p1', 'en-w01-l1-p2', 'en-w01-l1-p4', 'en-w01-l1-p5'],
    english: {
      examples: [
        { weak: "I'm in marketing, kind of, and doing stuff.", better: 'I work in real-estate marketing, mainly on video.', note: 'Compare with how you opened in week 1.' },
        { weak: 'I want to improve, like, everything.', better: "Next, I'd like to present more confidently at events.", note: 'A specific goal.' },
        { weak: 'And, yeah, so, that\'s me, I guess.', better: "That's a little about me.", note: 'A finished closing line.' },
      ],
      readAloud:
        "My name is Laila, / and I work in digital marketing. / Over the past few months, / I've been working on clearer, calmer speaking. / Something I'm proud of / is my first live Q&A. / That's a little about me.",
      rewrite: {
        original: "So, um, yeah, I'm, like, still in marketing, you know, the property stuff, and I've been doing, like, some new things, videos and stuff, I guess.",
        sample: "I still work in property marketing. Recently, I've been focusing on a new video series.",
      },
      selfReview: ['Did I answer the same prompt as in week 1?', 'Did I speak naturally rather than reading a script?'],
    },
  },
  {
    ...META,
    id: 'en-w17-l2',
    week: 17,
    order: 82,
    level: 'upper-intermediate',
    topic: 'Final review',
    title: 'Comparing clarity and finished thoughts',
    objective: 'Compare your week 1 and week 17 introductions for clarity, pauses and finished thoughts (self-assessment only).',
    minutes: 13,
    prerequisites: ['en-w17-l1'],
    explanation:
      "Now look at (or listen to) both introductions side by side. This is a self-assessment — there are no scores and no right answers. Focus on clarity: were your sentences shorter and more complete? Did you pause instead of using fillers? Did you finish your thoughts? Be as kind to yourself as you would be to a friend; progress is rarely a straight line.",
    vocab: [
      {
        id: 'en-w17-l2-p1',
        target: 'Compared with week 1, I …',
        meaning: 'Introduces a comparison with your starting point.',
        example: { target: 'Compared with week 1, I finish my sentences more clearly.', meaning: 'Comparing.' },
      },
      {
        id: 'en-w17-l2-p2',
        target: "I've noticed that I …",
        meaning: 'Shares a personal observation.',
        example: { target: "I've noticed that I pause more and say 'you know' less.", meaning: 'Observation.' },
      },
      {
        id: 'en-w17-l2-p3',
        target: 'One clear improvement is …',
        meaning: 'Names a specific improvement.',
        example: { target: 'One clear improvement is my closing line.', meaning: 'Improvement.' },
      },
      {
        id: 'en-w17-l2-p4',
        target: 'I still find … challenging.',
        meaning: 'Names an ongoing challenge honestly and without self-criticism.',
        example: { target: 'I still find long answers challenging when I am tired.', meaning: 'Honest challenge.' },
      },
    ],
    practice: [
      {
        kind: 'selfcheck',
        id: 'en-w17-l2-q1',
        prompt: 'Clarity: compare the first two sentences of each introduction. Were they shorter, clearer or more complete in week 17? Write two sentences.',
        modelAnswer: 'Compared with week 1, my opening is much clearer: I gave my name and job in one sentence. In week 1, I started with "So, um, basically", and today I started directly.',
      },
      {
        kind: 'selfcheck',
        id: 'en-w17-l2-q2',
        prompt: 'Pauses and fillers: did you notice more comfortable pauses or fewer fillers? Write one or two sentences — any change counts.',
        modelAnswer: "I've noticed that I paused twice instead of saying 'you know'. I still said 'like' once, and that's okay.",
      },
      {
        kind: 'selfcheck',
        id: 'en-w17-l2-q3',
        prompt: 'Finished thoughts: did your introduction end with a clear closing? Write one sentence about your ending in each version.',
        modelAnswer: "In week 1, my introduction faded out with 'so yeah'. This time, I finished with 'That's a little about me' and stopped.",
      },
      {
        kind: 'mcq',
        id: 'en-w17-l2-q4',
        prompt: 'You notice that one part of your week 17 answer was less fluent than you hoped. What is the most helpful response?',
        options: [
          'Decide the course did not work',
          'Note it kindly as something to keep practising, and also note what improved',
          'Delete both recordings',
        ],
        answerIndex: 1,
      },
    ],
    speaking: {
      prompt: 'Speak for 60–90 seconds about what you noticed when comparing the two introductions. Use "Compared with week 1…", "I\'ve noticed that…", "One clear improvement is…" and "I still find… challenging."',
      seconds: 90,
    },
    writing: 'Write a short note to your week-1 self: one thing you are glad you practised, and one piece of encouragement.',
    realLife: 'Tell one person you trust about one improvement you have noticed in your speaking.',
    reviewIds: ['en-w01-l3-p1', 'en-w01-l4-p1', 'en-w16-l1-p2'],
    english: {
      examples: [
        { weak: 'It is better, I think, maybe, a bit, or not.', better: 'Compared with week 1, my sentences are shorter and more finished.', note: 'A specific comparison.' },
        { weak: 'I am still bad at speaking.', better: 'I still find long spontaneous answers challenging.', note: 'Name the challenge without harsh self-judgement.' },
        { weak: 'Nothing changed.', better: "I've noticed that I pause more comfortably now.", note: 'Look for small, real changes.' },
      ],
      readAloud:
        "Compared with week 1, / I start more directly. / I've noticed that I pause / instead of saying 'you know'. / One clear improvement / is how I finish my sentences. / I still find long answers challenging, / and that's okay.",
      rewrite: {
        original: 'So, um, comparing, like, it is, you know, maybe better, a little, I don\'t know, some things, the pauses maybe, and, um, the end, kind of, yeah.',
        sample: 'Comparing the two, I can hear some improvement. I pause more naturally, and I finish my introduction with a clear closing line.',
      },
      selfReview: [
        'Clarity: were my sentences shorter and more complete?',
        'Pauses: did I pause instead of filling silence?',
        'Finished thoughts: did I end clearly?',
      ],
    },
  },
  {
    ...META,
    id: 'en-w17-l3',
    week: 17,
    order: 83,
    level: 'upper-intermediate',
    topic: 'Final review',
    title: 'Comparing vocabulary and confidence',
    objective: 'Reflect on your vocabulary variety and how confident you feel speaking (self-assessment only).',
    minutes: 13,
    prerequisites: ['en-w17-l2'],
    explanation:
      "Today's comparison looks at two more areas: vocabulary variety and confidence. Did you use more precise words, fewer vague ones and some new phrases? And how did speaking feel — calmer, more relaxed, more in control? Confidence is a feeling, so only you can judge it. Write down what you notice; these notes will guide your plan in lesson 5.",
    vocab: [
      {
        id: 'en-w17-l3-p1',
        target: 'I now tend to say … instead of …',
        meaning: 'Describes a vocabulary change.',
        example: { target: "I now tend to say 'effective' instead of 'good'.", meaning: 'Vocabulary change.' },
      },
      {
        id: 'en-w17-l3-p2',
        target: 'I feel more comfortable …ing',
        meaning: 'Describes growing confidence in an activity.',
        example: { target: 'I feel more comfortable speaking up in meetings.', meaning: 'Confidence.' },
      },
      {
        id: 'en-w17-l3-p3',
        target: 'My go-to phrase for … is …',
        meaning: 'Names a phrase you now rely on.',
        example: { target: "My go-to phrase for buying time is 'That's an interesting question.'", meaning: 'Favourite phrase.' },
        register: 'informal',
      },
      {
        id: 'en-w17-l3-p4',
        target: 'On a scale of 1 to 10, I\'d rate my … as …',
        meaning: 'Gives a personal self-rating (for your own reflection only).',
        example: { target: "On a scale of 1 to 10, I'd rate my confidence on calls as a 7 now.", meaning: 'Self-rating.' },
      },
    ],
    practice: [
      {
        kind: 'selfcheck',
        id: 'en-w17-l3-q1',
        prompt: "Vocabulary variety: list any vague words from week 1 ('thing', 'stuff', 'good', 'very', 'a lot') and the precise words you used (or could use) in week 17.",
        modelAnswer: "Week 1: 'stuff', 'good', 'a lot of things'. Week 17: 'a video series', 'effective', 'several projects'. I now tend to say 'focused on' instead of 'doing stuff with'.",
      },
      {
        kind: 'selfcheck',
        id: 'en-w17-l3-q2',
        prompt: 'Confidence: describe in two or three sentences how speaking felt in week 1 and how it felt in week 17. If you like, give each a private 1–10 rating.',
        modelAnswer: "In week 1, I felt rushed and worried about every word — maybe a 4 out of 10. This week, I felt calmer and let myself pause. On a scale of 1 to 10, I'd rate my confidence as a 6 or 7 now.",
      },
      {
        kind: 'selfcheck',
        id: 'en-w17-l3-q3',
        prompt: 'List your five go-to phrases from this course — the ones you actually use.',
        modelAnswer: "1) 'Let me think for a moment.' 2) 'The main issue is…' 3) 'So what you're saying is…' 4) 'Here's what I suggest.' 5) 'Let me put that another way.'",
      },
      {
        kind: 'mcq',
        id: 'en-w17-l3-q4',
        prompt: 'Who is the best judge of how confident you feel when you speak?',
        options: ['An app score', 'You', 'Nobody'],
        answerIndex: 1,
      },
    ],
    speaking: {
      prompt: 'Speak for about 90 seconds about your vocabulary and confidence: what changed, your go-to phrases, and what you would still like to develop.',
      seconds: 90,
    },
    realLife: 'Write your five go-to phrases on a card or in your phone notes, ready for daily use.',
    reviewIds: ['en-w03-l2-p1', 'en-w03-l3-p1', 'en-w13-l3-p1', 'en-w10-l2-p1'],
    english: {
      examples: [
        { weak: 'My words are better now, more words.', better: "I now tend to say 'precise' instead of 'very good'.", note: 'A specific example of change.' },
        { weak: 'I am confident, maybe, sometimes, a little.', better: 'I feel more comfortable starting conversations.', note: 'Name where you feel it.' },
        { weak: 'I like some phrases.', better: "My go-to phrase for recovering is 'Let me put that another way.'", note: 'Name the phrase.' },
      ],
      readAloud:
        "I now tend to say 'effective' / instead of 'good'. / I feel more comfortable / pausing before I answer. / My go-to phrase for buying time / is 'Let me think for a moment.' / There's still more to learn, / and I'm ready for it.",
      rewrite: {
        original: 'I think, like, my vocabulary is, you know, more, and I feel, um, better, basically, more confident and stuff, maybe, I don\'t know.',
        sample: "My vocabulary is more precise now, and I feel more confident — especially when I pause instead of rushing.",
      },
      selfReview: [
        'Vocabulary: did I use fewer vague words and more precise ones?',
        'Confidence: how did speaking feel compared with week 1?',
      ],
    },
  },
  {
    ...META,
    id: 'en-w17-l4',
    week: 17,
    order: 84,
    level: 'upper-intermediate',
    topic: 'Final review',
    title: 'Final showcase: your three-minute talk',
    objective: 'Deliver a three-minute talk about your journey, using the skills from the whole course.',
    minutes: 15,
    prerequisites: ['en-w17-l3'],
    explanation:
      "This is your showcase. Prepare a three-minute talk about your communication journey, or about any work topic you care about. Use a hook, a preview, a story with a turning point, a key message and a strong close. Breathe, pause, and enjoy it — you have practised every part of this. Recording is optional and private.",
    vocab: [
      {
        id: 'en-w17-l4-p1',
        target: 'When I started, …',
        meaning: 'Describes your starting point.',
        example: { target: 'When I started, I rushed every sentence.', meaning: 'Starting point.' },
      },
      {
        id: 'en-w17-l4-p2',
        target: 'What changed most was …',
        meaning: 'Highlights your biggest change.',
        example: { target: 'What changed most was how comfortable I feel with silence.', meaning: 'Biggest change.' },
      },
      {
        id: 'en-w17-l4-p3',
        target: 'The habit that helped most was …',
        meaning: 'Names the most useful habit.',
        example: { target: 'The habit that helped most was preparing my first sentence.', meaning: 'Key habit.' },
      },
      {
        id: 'en-w17-l4-p4',
        target: 'Looking ahead, …',
        meaning: 'Introduces future plans.',
        example: { target: 'Looking ahead, I want to present at our quarterly meeting.', meaning: 'Future.' },
      },
    ],
    practice: [
      {
        kind: 'selfcheck',
        id: 'en-w17-l4-q1',
        prompt: 'Write keyword notes for your three-minute talk: hook, preview, story (with turning point), key message, close.',
        modelAnswer: "Hook: 'Have you ever replayed a conversation and wished you'd said it more clearly?' Preview: where I started, what changed, what's next. Story: first client call this year — turning point: using a pause instead of 'um'. Key message: clarity is a habit. Close: 'Here's what I'd like you to remember: pause, then speak.'",
      },
      {
        kind: 'typed',
        id: 'en-w17-l4-q2',
        prompt: 'Complete: "What ___ most was my confidence on the phone."',
        answers: ['changed', 'improved'],
      },
      {
        kind: 'typed',
        id: 'en-w17-l4-q3',
        prompt: 'Complete: "Looking ___, I\'d like to start a weekly live video."',
        answers: ['ahead', 'forward'],
      },
    ],
    speaking: {
      prompt: 'Deliver your three-minute showcase talk from keyword notes. Include a hook, a preview, a story with a turning point, a key message, and a memorable close. Recover calmly from any lost word.',
      seconds: 180,
    },
    writing: 'After speaking, write three things you did well and one thing you want to keep practising.',
    realLife: 'If you would like to, share a version of this talk with a friend, a colleague or (only if you choose) your channel audience.',
    reviewIds: ['en-w15-l5-p2', 'en-w15-l1-p2', 'en-w16-l3-p3', 'en-w13-l2-p1'],
    english: {
      examples: [
        { weak: 'So, um, I did a course, and it was, like, good.', better: 'When I started, I rushed every sentence. Today, I let myself pause.', note: 'Before → after.' },
        { weak: 'Many things changed, a lot.', better: 'What changed most was how I finish my thoughts.', note: 'One clear change.' },
        { weak: 'Okay, that\'s it, thanks, bye.', better: "Here's what I'd like you to remember: pause, then speak. Thank you for listening.", note: 'Memorable close.' },
      ],
      readAloud:
        "When I started, / I rushed every sentence / and filled every silence. / What changed most / was how I feel about pauses. / The habit that helped most / was preparing my first sentence. / Looking ahead, / I want to keep practising / every single week.",
      rewrite: {
        original: 'So, at the start, um, I was, like, not good, you know, too fast and stuff, and now, um, it is better, basically, I pause more and things, so, yeah, the future, more practice, I guess.',
        sample: 'When I started, I spoke too fast. Now I pause more and finish my sentences. Looking ahead, I plan to keep practising every week.',
      },
      selfReview: ['Did my talk have a clear hook and a clear close?', 'Did I include a story with a turning point?'],
    },
  },
  {
    ...META,
    id: 'en-w17-l5',
    week: 17,
    order: 85,
    level: 'upper-intermediate',
    topic: 'Final review',
    title: 'Your continuation plan',
    objective: 'Build a simple, realistic plan to keep improving after the course.',
    minutes: 14,
    prerequisites: ['en-w17-l4'],
    explanation:
      "Communication skills grow with regular, small practice. A good plan is specific, realistic and kind: one clear goal, a few short practice habits, a simple way to notice progress, and a plan for missed days. Use your notes from lessons 2 and 3 to choose your focus. You can repeat any lesson in this course whenever you like.",
    vocab: [
      {
        id: 'en-w17-l5-p1',
        target: 'My goal for the next three months is …',
        meaning: 'States one clear, time-bound goal.',
        example: { target: 'My goal for the next three months is to lead one meeting a week.', meaning: 'Goal.' },
      },
      {
        id: 'en-w17-l5-p2',
        target: "I'll practise by …ing",
        meaning: 'Describes a specific practice habit.',
        example: { target: "I'll practise by recording a one-minute summary every Friday.", meaning: 'Habit.' },
      },
      {
        id: 'en-w17-l5-p3',
        target: "I'll notice progress by …",
        meaning: 'Describes how you will check your progress.',
        example: { target: "I'll notice progress by repeating the baseline introduction every month.", meaning: 'Tracking.' },
      },
      {
        id: 'en-w17-l5-p4',
        target: "If I miss a day, I'll simply …",
        meaning: 'A kind plan for missed practice.',
        example: { target: "If I miss a day, I'll simply continue the next day — no catching up needed.", meaning: 'Self-compassion plan.' },
      },
      {
        id: 'en-w17-l5-p5',
        target: "I'll review this plan on …",
        meaning: 'Sets a date to check and adjust the plan.',
        example: { target: "I'll review this plan on the first of next month.", meaning: 'Review date.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w17-l5-q1',
        prompt: 'Which goal is most useful?',
        options: [
          'Be perfect at English.',
          'Give a structured 60-second update in every weekly meeting for the next three months.',
          'Never say a filler word again.',
        ],
        answerIndex: 1,
        explanation: 'Specific, realistic and kind — and it does not demand perfection.',
      },
      {
        kind: 'typed',
        id: 'en-w17-l5-q2',
        prompt: 'Complete: "I\'ll ___ this plan at the end of the month."',
        answers: ['review', 'check', 'revisit'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w17-l5-q3',
        prompt: 'Write your continuation plan using all five phrases from this lesson.',
        modelAnswer: "My goal for the next three months is to speak up with one structured point in every team meeting. I'll practise by reading a short text aloud with pauses three times a week and recording a one-minute summary every Friday. I'll notice progress by repeating the baseline introduction on the first of each month. If I miss a day, I'll simply continue the next day. I'll review this plan on the first of next month.",
      },
    ],
    roleplay: [
      {
        id: 'en-w17-l5-n1',
        speaker: 'Mentor',
        target: 'So, you finished the course! How do you feel about your speaking now?',
        meaning: 'A mentor or friend asks about your progress.',
        choices: [
          {
            text: "Compared with when I started, I feel calmer. One clear improvement is that I pause instead of filling silence.",
            meaning: 'Specific, balanced reflection.',
            next: 'en-w17-l5-n2',
            ok: true,
            feedback: 'Specific and honest — great reflection.',
          },
          {
            text: "Oh, still terrible, I'll never be good at this.",
            meaning: 'Harsh self-judgement.',
            next: 'en-w17-l5-n2',
            ok: false,
            feedback: 'Be as kind to yourself as you would be to a friend. Name one real improvement.',
          },
        ],
      },
      {
        id: 'en-w17-l5-n2',
        speaker: 'Mentor',
        target: "That's great to hear. What do you want to focus on next?",
        meaning: 'Asks about the next goal.',
        choices: [
          {
            text: 'My goal for the next three months is to give a short, structured update in every weekly meeting.',
            meaning: 'A clear, realistic goal.',
            next: 'en-w17-l5-n3',
            ok: true,
            feedback: 'Specific and achievable.',
          },
          {
            text: 'I want to be perfect and never make a mistake.',
            meaning: 'Unrealistic goal.',
            next: 'en-w17-l5-n3',
            ok: false,
            feedback: 'Perfection is not a useful goal. Choose something specific and achievable.',
          },
        ],
      },
      {
        id: 'en-w17-l5-n3',
        speaker: 'Mentor',
        target: 'And how will you keep practising when life gets busy?',
        meaning: 'Asks about habits and setbacks.',
        choices: [
          {
            text: "I'll practise by reading aloud for five minutes on weekdays. If I miss a day, I'll simply continue the next day.",
            meaning: 'Small habit and a kind plan for missed days.',
            next: 'en-w17-l5-n4',
            ok: true,
            feedback: 'Small, kind and sustainable.',
          },
          {
            text: "I'll practise three hours every day, and if I miss one day, I'll start the whole course again.",
            meaning: 'Unsustainable and harsh.',
            next: 'en-w17-l5-n4',
            ok: false,
            feedback: 'Short, regular practice works better than huge, rigid plans.',
          },
        ],
      },
      {
        id: 'en-w17-l5-n4',
        speaker: 'Mentor',
        target: 'Sounds like a solid plan. When will you check how it is going?',
        meaning: 'Asks about a review date.',
        choices: [
          {
            text: "I'll review this plan on the first of next month, and I'll repeat my baseline introduction to compare.",
            meaning: 'Clear review date and a way to notice progress.',
            next: null,
            ok: true,
            feedback: 'A complete plan. Well done on finishing the course!',
          },
          {
            text: 'Maybe some time, I don\'t know.',
            meaning: 'No review date.',
            next: null,
            ok: false,
            feedback: 'Choose a specific date so the plan stays alive.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Present your continuation plan aloud for 90–120 seconds, as if telling a mentor: your goal, your practice habits, how you will notice progress, what you will do on missed days, and when you will review the plan.',
      seconds: 120,
    },
    writing: 'Write your final plan in five lines and save it where you will see it often.',
    realLife: 'Put your review date in your calendar today. Choose one lesson from this course to repeat next week.',
    reviewIds: ['en-w17-l2-p3', 'en-w17-l3-p3', 'en-w17-l4-p4', 'en-w01-l1-p4'],
    english: {
      examples: [
        { weak: 'I will practise a lot, always, every time.', better: "I'll practise by reading aloud for five minutes on weekdays.", note: 'Small and specific.' },
        { weak: 'If I fail, everything is ruined.', better: "If I miss a day, I'll simply continue tomorrow.", note: 'Kind plans last longer.' },
        { weak: 'Someday I will check.', better: "I'll review this plan on the 1st of next month.", note: 'A real date.' },
      ],
      readAloud:
        "My goal for the next three months / is to speak up in every team meeting. / I'll practise by reading aloud / for five minutes a day. / If I miss a day, / I'll simply continue the next one. / I'll review this plan / at the end of the month.",
      rewrite: {
        original: 'So my plan is, like, to practise, you know, more, and stuff, maybe every day, or when I can, and, um, be better, basically, at speaking and things.',
        sample: "My plan is to practise for ten minutes, four days a week, focusing on short structured answers. I'll review my progress at the end of each month.",
      },
      selfReview: ['Is my goal specific and realistic?', 'Do I have a kind plan for missed days?', 'Have I set a review date?'],
    },
  },
];
