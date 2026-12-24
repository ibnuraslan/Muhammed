import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 1 — Foundations: baseline, short sentences, comfortable pauses, finished thoughts. */
export const EN_WEEK_01: Lesson[] = [
  {
    ...META,
    id: 'en-w01-l1',
    week: 1,
    order: 1,
    level: 'intermediate',
    topic: 'Foundations',
    title: 'Your starting point: introduce yourself',
    objective: 'Give a 30–60 second self-introduction as a private baseline that you will repeat in week 17.',
    minutes: 12,
    prerequisites: [],
    explanation:
      "This first lesson is a snapshot, not a test. You will introduce yourself for 30 to 60 seconds, the way you speak today. There is no right or wrong version, and hesitation is completely normal. In week 17 you will answer the same prompt again and compare, so keep your notes (and your recording, if you choose to make one) somewhere private.",
    vocab: [
      {
        id: 'en-w01-l1-p1',
        target: 'My name is …, and I work in …',
        meaning: 'A clean two-part opening: who you are, then what you do.',
        example: { target: 'My name is Sam, and I work in real-estate marketing.', meaning: 'Opening a self-introduction.' },
      },
      {
        id: 'en-w01-l1-p2',
        target: "These days, I'm focused on …",
        meaning: 'Introduces your current priority or project.',
        example: { target: "These days, I'm focused on short videos for new property launches.", meaning: 'Adding what you are working on now.' },
      },
      {
        id: 'en-w01-l1-p3',
        target: 'Outside work, I enjoy …',
        meaning: 'Adds a personal detail without over-explaining.',
        example: { target: 'Outside work, I enjoy long walks and trying new cafés.', meaning: 'Sharing a hobby.' },
      },
      {
        id: 'en-w01-l1-p4',
        target: "One thing I'd like to improve is …",
        meaning: 'States a personal goal calmly and directly.',
        example: { target: "One thing I'd like to improve is how clearly I explain ideas in meetings.", meaning: 'Naming a goal.' },
      },
      {
        id: 'en-w01-l1-p5',
        target: "That's a little about me.",
        meaning: 'Closes an introduction so it does not trail off.',
        example: { target: "That's a little about me. I'm glad to be here.", meaning: 'Ending a self-introduction.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w01-l1-q1',
        prompt: 'Which opening is clearest?',
        options: [
          "So, um, basically I'm, like, in marketing and stuff.",
          'My name is Lina, and I work in digital marketing.',
          'I mean, you know, marketing, things like that, yeah.',
        ],
        answerIndex: 1,
        explanation: 'It gives two facts in one complete sentence, with no filler.',
      },
      {
        kind: 'typed',
        id: 'en-w01-l1-q2',
        prompt: "Complete the closing line: \"That's a little ___ me.\"",
        answers: ['about'],
        hint: 'A short preposition.',
      },
      {
        kind: 'match',
        id: 'en-w01-l1-q3',
        prompt: 'Match each part of an introduction to a phrase.',
        pairs: [
          { left: 'Who you are and what you do', right: 'My name is …, and I work in …' },
          { left: 'Your current project', right: "These days, I'm focused on …" },
          { left: 'A personal detail', right: 'Outside work, I enjoy …' },
          { left: 'Closing', right: "That's a little about me." },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w01-l1-q4',
        prompt: 'Write a four-sentence introduction using at least three of the phrases above.',
        modelAnswer:
          "My name is Adam, and I work in digital marketing for a property company. These days, I'm focused on video ads for new apartment projects. Outside work, I enjoy football and cooking. That's a little about me.",
      },
    ],
    speaking: {
      prompt:
        'Baseline: introduce yourself for 30–60 seconds. Say your name, your work, what you are focused on now, something you enjoy, and one thing you would like to improve. Recording is optional and stays private on your device. Do not rehearse it many times — today\'s natural version is the point. You will repeat this exact prompt in week 17.',
      seconds: 60,
    },
    writing:
      'After speaking, write three honest notes: what felt easy, what felt harder, and any filler words you noticed. Keep them for week 17.',
    realLife:
      'Save your notes (or recording) with today\'s date in a private place. If you meet someone new this week, try the two-part opening: your name, then your work.',
    reviewIds: [],
    english: {
      examples: [
        { weak: "So yeah, I'm, like, doing marketing, basically.", better: 'I work in marketing.', note: 'Start with the core fact. Short is strong.' },
        { weak: 'I do videos and posts and ads and things like that.', better: 'I create videos, social posts and online ads.', note: "Name the items instead of ending with 'things like that'." },
        { weak: 'I want to be better at, you know, speaking and stuff.', better: 'I want to speak more clearly in meetings.', note: 'A specific goal is easier to say and easier to work on.' },
      ],
      readAloud:
        "My name is Daniel, / and I work in digital marketing. / These days, / I'm focused on video content for property launches. / Outside work, / I enjoy reading and time with my family. / That's a little about me.",
      rewrite: {
        original:
          "So, um, I'm basically, like, in marketing, you know, real estate stuff, and I do the videos and, I mean, things like that.",
        sample: 'I work in real-estate marketing, and I mainly create videos.',
      },
      selfReview: [
        'Did I give my name and my work in the first two sentences?',
        'Did I finish with a clear closing line?',
      ],
    },
  },
  {
    ...META,
    id: 'en-w01-l2',
    week: 1,
    order: 2,
    level: 'intermediate',
    topic: 'Foundations',
    title: 'One idea per sentence',
    objective: 'Speak in short, complete sentences that each carry one main idea.',
    minutes: 12,
    prerequisites: ['en-w01-l1'],
    explanation:
      "Long, joined-up sentences are hard to finish and hard to follow. When you say one idea, stop, and then say the next idea, both you and your listener stay on track. A full stop in writing is a small pause in speech. Short sentences are not 'too simple' — they sound calm and confident.",
    vocab: [
      {
        id: 'en-w01-l2-p1',
        target: 'The main point is …',
        meaning: 'Puts your key idea first so the listener knows what matters.',
        example: { target: 'The main point is that the launch moves to Monday.', meaning: 'Leading with the key fact.' },
      },
      {
        id: 'en-w01-l2-p2',
        target: 'Here is why.',
        meaning: 'A short bridge sentence before a reason.',
        example: { target: 'We need a new thumbnail. Here is why. The current one is too dark.', meaning: 'Introducing a reason.' },
      },
      {
        id: 'en-w01-l2-p3',
        target: 'In short, …',
        meaning: 'Signals a one-sentence summary.',
        example: { target: 'In short, the ad works, but the landing page needs fixing.', meaning: 'Summing up briefly.' },
      },
      {
        id: 'en-w01-l2-p4',
        target: 'There are two things to know.',
        meaning: 'Tells the listener how many points are coming, so you can deliver them one by one.',
        example: { target: 'There are two things to know. First, the budget is fixed. Second, the deadline is Friday.', meaning: 'Organising points.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w01-l2-q1',
        prompt: 'Which version is easiest to follow?',
        options: [
          'The video is ready and I sent it to the client and they want changes and I think we can do it by tomorrow.',
          'The video is ready. I sent it to the client. They want a few changes. We can finish them by tomorrow.',
          'So the video, which is ready, the client, I sent it, wants changes, tomorrow maybe.',
        ],
        answerIndex: 1,
        explanation: 'Four short sentences, four clear ideas, in a logical order.',
      },
      {
        kind: 'typed',
        id: 'en-w01-l2-q2',
        prompt: 'Fill the gap with one word: "___ short, the campaign is on track."',
        answers: ['In'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w01-l2-q3',
        prompt:
          "Split this into short sentences: 'I went to the property viewing and the apartment was bigger than I expected and the light was great so I filmed a lot of clips.'",
        modelAnswer:
          'I went to the property viewing. The apartment was bigger than I expected. The light was great. So I filmed a lot of clips.',
      },
      {
        kind: 'mcq',
        id: 'en-w01-l2-q4',
        prompt: "What does 'There are two things to know' help you do?",
        options: ['Sound more formal', 'Organise your points one at a time', 'Avoid answering the question'],
        answerIndex: 1,
      },
    ],
    speaking: {
      prompt:
        'Describe what you did yesterday in 6–8 short sentences. Pause briefly at the end of each sentence before starting the next one.',
      seconds: 45,
    },
    writing: 'Write five short sentences about a project you are working on. Each sentence should have one idea only.',
    realLife:
      'In one message or conversation today, put your main point in the first sentence. Notice whether the reply comes faster.',
    reviewIds: ['en-w01-l1-p1', 'en-w01-l1-p5'],
    english: {
      examples: [
        {
          weak: 'So the client called and they were asking about the price and also the parking and also when they can visit.',
          better: 'The client called. They asked about the price, the parking and a visit date.',
          note: 'Group related details into one tidy sentence instead of chaining with "and also".',
        },
        {
          weak: "I think maybe the post didn't do well because, like, the timing, I'm not sure.",
          better: "The post didn't perform well. I think the timing was the problem.",
          note: 'State the fact first, then your opinion in a separate sentence.',
        },
        {
          weak: 'Basically what I want to say is that we should, you know, post more often.',
          better: 'We should post more often.',
          note: 'Remove the warm-up words and say the idea.',
        },
      ],
      readAloud:
        'The new listing is live. / It has three bedrooms. / The kitchen was renovated last year. / We expect strong interest. / The first viewing is on Saturday.',
      rewrite: {
        original:
          "So I was thinking that maybe we could, like, change the cover photo because the current one is kind of dark and people don't really click on it much I think.",
        sample: "Let's change the cover photo. The current one is quite dark. I don't think people are clicking on it.",
      },
    },
  },
  {
    ...META,
    id: 'en-w01-l3',
    week: 1,
    order: 3,
    level: 'intermediate',
    topic: 'Foundations',
    title: 'The comfortable pause',
    objective: "Replace filler phrases like 'you know', 'like' and 'basically' with a short, relaxed pause.",
    minutes: 12,
    prerequisites: ['en-w01-l2'],
    explanation:
      "Filler words usually appear when we need a moment to think. The moment itself is fine — everyone needs it. Instead of filling it with sound, you can simply pause and breathe. To you a pause feels long; to a listener it sounds thoughtful. If a filler slips out, that is normal: notice it kindly and keep going.",
    vocab: [
      {
        id: 'en-w01-l3-p1',
        target: 'Let me think for a moment.',
        meaning: 'Openly takes thinking time instead of filling it.',
        example: { target: 'Good question. Let me think for a moment.', meaning: 'Before answering a question.' },
      },
      {
        id: 'en-w01-l3-p2',
        target: 'Good question.',
        meaning: 'A brief, honest acknowledgement that also gives you a second to think. Use it only when you mean it.',
        example: { target: 'Good question. The price includes parking.', meaning: 'Responding to a client.' },
      },
      {
        id: 'en-w01-l3-p3',
        target: '(pause) … So, …',
        meaning: "A clean restart after a pause. 'So' here begins a conclusion, not a filler.",
        example: { target: '(pause) So, the best option is the morning slot.', meaning: 'Resuming after a pause.' },
      },
      {
        id: 'en-w01-l3-p4',
        target: 'Let me start again.',
        meaning: 'A calm reset when a sentence goes in the wrong direction.',
        example: { target: 'We could post on — let me start again. We should post on Tuesday.', meaning: 'Restarting a sentence.' },
      },
      {
        id: 'en-w01-l3-p5',
        target: 'To be specific, …',
        meaning: "Replaces vague endings like 'and stuff' with a concrete detail.",
        example: { target: 'To be specific, we need two short videos and one photo post.', meaning: 'Adding detail.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w01-l3-q1',
        prompt: 'A client asks a question you were not expecting. What is the most natural first step?',
        options: [
          "Say 'um, like, you know' until an idea arrives",
          "Say 'Good question. Let me think for a moment.' and pause",
          'Change the subject',
        ],
        answerIndex: 1,
        explanation: 'Naming the pause makes it feel deliberate and calm.',
      },
      {
        kind: 'typed',
        id: 'en-w01-l3-q2',
        prompt: 'Complete the reset phrase: "Let me ___ again."',
        answers: ['start', 'try'],
      },
      {
        kind: 'match',
        id: 'en-w01-l3-q3',
        prompt: 'Match each filler habit with a better option.',
        pairs: [
          { left: 'you know, like …', right: 'A short silent pause' },
          { left: 'and stuff', right: 'To be specific, …' },
          { left: 'um, um, um (while thinking)', right: 'Let me think for a moment.' },
          { left: 'a sentence that went wrong', right: 'Let me start again.' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w01-l3-q4',
        prompt: "Rewrite with pauses (/) instead of fillers: 'So, like, the shoot is, you know, on Thursday, and, basically, we need the keys, like, early.'",
        modelAnswer: 'The shoot is on Thursday. / We need the keys early.',
      },
    ],
    speaking: {
      prompt:
        'Answer this question for 45 seconds: "What does a normal workday look like for you?" Each time you feel a filler coming, try a short pause instead. If a filler comes out anyway, just continue — that is fine.',
      seconds: 45,
    },
    realLife:
      'In one conversation today, allow yourself one deliberate two-second pause before answering a question. Notice how the other person reacts (usually, they simply wait).',
    reviewIds: ['en-w01-l2-p1', 'en-w01-l1-p2'],
    english: {
      examples: [
        { weak: 'It was, like, really busy, you know?', better: 'It was very busy.', note: "'Like' and 'you know' add sound, not meaning." },
        { weak: 'Basically, the ad is, basically, ready.', better: 'The ad is ready.', note: "'Basically' rarely changes the meaning — drop it." },
        { weak: 'We need logos, colours and stuff.', better: 'We need the logo, the colour palette and the fonts.', note: "Swap 'and stuff' for the actual items." },
        { weak: 'I mean, I mean, the price is fair.', better: '(pause) The price is fair.', note: 'A pause gives the same thinking time without repetition.' },
      ],
      readAloud:
        'Good question. / Let me think for a moment. / (pause) / The apartment is available from June. / The rent includes parking. / Would you like to arrange a visit?',
      rewrite: {
        original: "So, like, the new campaign is, you know, basically about families and, I mean, things like that.",
        sample: 'The new campaign is aimed at young families.',
      },
      selfReview: ['Did I let at least one pause happen without filling it?', 'Was I kind to myself when a filler slipped out?'],
    },
  },
  {
    ...META,
    id: 'en-w01-l4',
    week: 1,
    order: 4,
    level: 'intermediate',
    topic: 'Foundations',
    title: 'Finishing your thoughts',
    objective: 'Land every sentence with a clear ending instead of trailing off.',
    minutes: 12,
    prerequisites: ['en-w01-l3'],
    explanation:
      "Many speakers start strong and then fade out with 'so…', 'and yeah…' or 'things like that'. A finished thought has a clear end: your voice goes down slightly and you stop. Decide your last word before you reach it. If you lose the end, it is fine to pause and add a short closing sentence.",
    vocab: [
      {
        id: 'en-w01-l4-p1',
        target: "That's the plan.",
        meaning: 'A firm full stop after explaining what will happen.',
        example: { target: "We'll film on Friday and post on Monday. That's the plan.", meaning: 'Closing an explanation.' },
      },
      {
        id: 'en-w01-l4-p2',
        target: "That's all from me.",
        meaning: 'Ends your turn in a meeting clearly.',
        example: { target: "The ads are live and the budget is on track. That's all from me.", meaning: 'Finishing an update.' },
      },
      {
        id: 'en-w01-l4-p3',
        target: 'So the answer is …',
        meaning: 'Brings a long explanation back to a direct conclusion.',
        example: { target: 'So the answer is yes — the unit is still available.', meaning: 'Concluding a reply.' },
      },
      {
        id: 'en-w01-l4-p4',
        target: 'Does that make sense?',
        meaning: 'A clear ending that hands the turn to the listener.',
        example: { target: 'We post first, then boost the best one. Does that make sense?', meaning: 'Checking understanding.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w01-l4-q1',
        prompt: 'Which ending sounds finished?',
        options: [
          'We can meet on Tuesday, so, yeah, and…',
          'We can meet on Tuesday or, like, whatever…',
          'We can meet on Tuesday at ten.',
        ],
        answerIndex: 2,
      },
      {
        kind: 'typed',
        id: 'en-w01-l4-q2',
        prompt: 'Complete: "We\'ll post the video on Monday. That\'s the ___."',
        answers: ['plan'],
      },
      {
        kind: 'mcq',
        id: 'en-w01-l4-q3',
        prompt: 'You lose the end of your sentence in a meeting. What is a good recovery?',
        options: [
          "Keep adding 'and… and…'",
          'Pause, then add a short closing sentence such as "So the answer is yes."',
          'Apologise many times',
        ],
        answerIndex: 1,
      },
      {
        kind: 'selfcheck',
        id: 'en-w01-l4-q4',
        prompt: "Give this update a clear ending: 'The photos are edited, the caption is written, and, um, so yeah…'",
        modelAnswer: "The photos are edited and the caption is written. The post is ready to go. That's all from me.",
      },
    ],
    speaking: {
      prompt:
        'Give a 45-second update on something you are doing this week (work, study or home). End with one of the closing phrases from this lesson and then stop — let the silence sit.',
      seconds: 45,
    },
    writing: 'Write a three-sentence update and underline the last word of each sentence. Is each last word strong and clear?',
    realLife: "In your next voice note or meeting turn, finish with 'That's all from me' or 'That's the plan' and stop.",
    reviewIds: ['en-w01-l3-p1', 'en-w01-l2-p3'],
    english: {
      examples: [
        { weak: 'The meeting went well, so, yeah…', better: 'The meeting went well. They approved the budget.', note: 'Replace the fade-out with one more concrete fact.' },
        { weak: 'We could try the blue design or, I don\'t know…', better: 'We could try the blue design. I think it suits the brand.', note: 'Finish with your view, not uncertainty.' },
        { weak: 'He wants the report and the photos and…', better: 'He wants the report and the photos by Thursday.', note: 'Add the missing detail that completes the idea.' },
      ],
      readAloud:
        "The viewing went well. / The buyers liked the balcony / and asked about the school nearby. / They will call us on Friday. / That's the update.",
      rewrite: {
        original: "So we talked to the agency and they said, like, maybe next week, or, I don't know, so yeah…",
        sample: 'We spoke to the agency. They expect to deliver next week, but the date is not confirmed yet.',
      },
    },
  },
  {
    ...META,
    id: 'en-w01-l5',
    week: 1,
    order: 5,
    level: 'intermediate',
    topic: 'Foundations',
    title: 'Natural pace and meeting someone new',
    objective: 'Use a relaxed pace and pauses at punctuation while introducing yourself in a short conversation.',
    minutes: 14,
    prerequisites: ['en-w01-l4'],
    explanation:
      'A natural pace is not slow and robotic, and not rushed. Pause briefly at commas and a little longer at full stops. Slowing down slightly gives you time to choose words, and listeners hear you as calm. Today you will practise this in a short first-meeting conversation.',
    vocab: [
      {
        id: 'en-w01-l5-p1',
        target: "Nice to meet you. I'm …",
        meaning: 'A simple, friendly start to a first conversation.',
        example: { target: "Nice to meet you. I'm Karim.", meaning: 'Meeting someone at an event.' },
      },
      {
        id: 'en-w01-l5-p2',
        target: 'I help … (who) with … (what).',
        meaning: 'Describes your job by its result for others — easy to understand.',
        example: { target: 'I help property developers find buyers online.', meaning: 'Explaining your job simply.' },
      },
      {
        id: 'en-w01-l5-p3',
        target: 'How about you?',
        meaning: 'Returns the question and keeps the conversation balanced.',
        example: { target: 'I work in marketing. How about you?', meaning: 'Turning the conversation to the other person.' },
      },
      {
        id: 'en-w01-l5-p4',
        target: 'What brings you here?',
        meaning: 'A friendly question for events and gatherings.',
        example: { target: 'So, what brings you here tonight?', meaning: 'Starting small talk.' },
      },
      {
        id: 'en-w01-l5-p5',
        target: 'It was great talking to you.',
        meaning: 'A polite way to end a conversation.',
        example: { target: 'It was great talking to you. Enjoy the rest of the evening.', meaning: 'Leaving a conversation.' },
      },
    ],
    dialogue: [
      { speaker: 'A', target: "Hi, I don't think we've met. I'm Sara.", meaning: 'Opening.' },
      { speaker: 'B', target: "Nice to meet you, Sara. I'm Yusuf.", meaning: 'Simple reply with name.' },
      { speaker: 'A', target: 'What do you do, Yusuf?', meaning: 'Question about work.' },
      { speaker: 'B', target: 'I work in digital marketing. I help property developers find buyers online. How about you?', meaning: 'Two short sentences, then a return question.' },
      { speaker: 'A', target: "I'm an interior designer.", meaning: 'Answer.' },
      { speaker: 'B', target: 'Oh, interesting. We probably work with some of the same projects.', meaning: 'Finding a connection.' },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w01-l5-q1',
        prompt: "Where do you pause in: 'I work in marketing, mainly video, and I enjoy it.'?",
        options: ['Nowhere — say it quickly', 'After each comma and at the full stop', 'After every word'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w01-l5-q2',
        prompt: 'Return the question in three words: "I work in sales. ___ ___ ___?"',
        answers: ['How about you', 'What about you', 'And you'],
        hint: 'Starts with How or What.',
      },
      {
        kind: 'match',
        id: 'en-w01-l5-q3',
        prompt: 'Match the moment to the phrase.',
        pairs: [
          { left: 'Starting', right: "Nice to meet you. I'm …" },
          { left: 'Describing your job', right: 'I help … with …' },
          { left: 'Keeping it balanced', right: 'How about you?' },
          { left: 'Ending', right: 'It was great talking to you.' },
        ],
      },
    ],
    roleplay: [
      {
        id: 'en-w01-l5-n1',
        speaker: 'Guest',
        target: "Hi! I don't think we've met. What do you do?",
        meaning: 'A stranger at a business event starts a conversation.',
        choices: [
          {
            text: "Hi, I'm Omar. I work in marketing for a property developer.",
            meaning: 'Name plus job in one clear sentence.',
            next: 'en-w01-l5-n2',
            ok: true,
            feedback: 'Clear and complete. The listener now knows who you are and what you do.',
          },
          {
            text: "Oh, um, it's kind of, like, marketing stuff, you know, basically.",
            meaning: 'Vague, with several fillers.',
            next: 'en-w01-l5-n2',
            ok: false,
            feedback: 'The idea is there, but fillers hide it. Try: name, then job, then stop.',
          },
        ],
      },
      {
        id: 'en-w01-l5-n2',
        speaker: 'Guest',
        target: 'Oh nice. What kind of marketing?',
        meaning: 'Asks for more detail.',
        choices: [
          {
            text: 'Mostly video. I make short videos for new apartment projects. How about you?',
            meaning: 'Short sentences, a concrete detail and a return question.',
            next: 'en-w01-l5-n3',
            ok: true,
            feedback: 'Great — specific detail and you kept the conversation balanced.',
          },
          {
            text: 'Everything, really. Videos, posts, things like that, and, yeah…',
            meaning: 'Vague and trails off.',
            next: 'en-w01-l5-n3',
            ok: false,
            feedback: "'Things like that… yeah' trails off. Name one main thing and finish the sentence.",
          },
        ],
      },
      {
        id: 'en-w01-l5-n3',
        speaker: 'Guest',
        target: 'I run a small furniture shop. Anyway, I should find my friend. Nice meeting you!',
        meaning: 'The guest is ending the conversation.',
        choices: [
          {
            text: 'It was great talking to you. Good luck with the shop!',
            meaning: 'A warm, finished closing.',
            next: null,
            ok: true,
            feedback: 'A clear, friendly ending.',
          },
          {
            text: 'Oh, okay, so, um, yeah…',
            meaning: 'An unfinished ending.',
            next: null,
            ok: false,
            feedback: "Try a full closing line such as 'It was great talking to you.'",
          },
        ],
      },
    ],
    speaking: {
      prompt:
        'Imagine you are at a networking event. Introduce yourself, describe your work with "I help … with …", and ask the other person a question. Pause at each comma and full stop. Aim for 45 seconds.',
      seconds: 45,
    },
    realLife:
      'Read one short paragraph (a news item or a property description) aloud at a relaxed pace, pausing at every comma and full stop.',
    reviewIds: ['en-w01-l4-p2', 'en-w01-l1-p3', 'en-w01-l3-p2'],
    english: {
      examples: [
        { weak: 'Imarketingvideosforproperties (said very fast)', better: 'I make marketing videos, / mainly for properties.', note: 'A slightly slower pace with one pause is easier to understand.' },
        { weak: "I'm in, like, the property thing, online.", better: 'I help property developers sell homes online.', note: "'I help … with …' turns a vague job title into a clear picture." },
        { weak: 'Yeah, me too, so, okay.', better: 'Me too. How about you — how long have you been in the industry?', note: 'Return a question to keep the conversation alive.' },
      ],
      readAloud:
        'Nice to meet you. / My name is Leila, / and I work in marketing. / I help small agencies / reach buyers on social media. / How about you?',
      rewrite: {
        original: "Yeah so I'm, like, doing marketing for, you know, the property company, basically the videos and stuff.",
        sample: 'I work in marketing for a property company. I mainly make the videos.',
      },
      selfReview: ['Did I pause at commas and full stops?', 'Did I return at least one question?'],
    },
  },
];
