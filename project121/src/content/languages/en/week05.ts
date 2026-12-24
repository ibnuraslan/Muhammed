import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 5 — Storytelling: situation → problem → action → result. */
export const EN_WEEK_05: Lesson[] = [
  {
    ...META,
    id: 'en-w05-l1',
    week: 5,
    order: 21,
    level: 'intermediate',
    topic: 'Storytelling',
    title: 'The four-part story',
    objective: 'Tell a short story using situation → problem → action → result.',
    minutes: 13,
    prerequisites: ['en-w04-l5'],
    explanation:
      "Most good short stories follow four steps: the situation (where and when), the problem (what went wrong or what was needed), the action (what you did) and the result (what happened). Having this map in your head means you always know what comes next, which reduces hesitation. Each step can be just one or two sentences.",
    vocab: [
      {
        id: 'en-w05-l1-p1',
        target: 'It was … and I was …',
        meaning: 'Sets the situation: time, place, what you were doing.',
        example: { target: 'It was the week before a big launch, and I was editing late every night.', meaning: 'Situation.' },
      },
      {
        id: 'en-w05-l1-p2',
        target: 'The problem was (that) …',
        meaning: 'Introduces the problem clearly.',
        example: { target: 'The problem was that the main video file was corrupted.', meaning: 'Problem.' },
      },
      {
        id: 'en-w05-l1-p3',
        target: 'So I decided to …',
        meaning: 'Introduces your action.',
        example: { target: 'So I decided to rebuild it from the raw clips.', meaning: 'Action.' },
      },
      {
        id: 'en-w05-l1-p4',
        target: 'In the end, …',
        meaning: 'Introduces the final result.',
        example: { target: 'In the end, we launched on time.', meaning: 'Result.' },
      },
    ],
    practice: [
      {
        kind: 'match',
        id: 'en-w05-l1-q1',
        prompt: 'Match each story part to an example sentence.',
        pairs: [
          { left: 'Situation', right: 'It was my first week at a new agency.' },
          { left: 'Problem', right: 'The problem was that nobody had shared the brand guidelines.' },
          { left: 'Action', right: 'So I decided to ask the designer for a quick call.' },
          { left: 'Result', right: 'In the end, I had everything I needed by lunchtime.' },
        ],
      },
      {
        kind: 'mcq',
        id: 'en-w05-l1-q2',
        prompt: 'Which part is missing? "It was Saturday morning. The car would not start. In the end, I arrived only ten minutes late."',
        options: ['Situation', 'Action', 'Result'],
        answerIndex: 1,
        explanation: 'We do not know what the speaker did to solve the problem.',
      },
      {
        kind: 'typed',
        id: 'en-w05-l1-q3',
        prompt: 'Complete: "In the ___, the client signed."',
        answers: ['end'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w05-l1-q4',
        prompt: 'Write a four-sentence story about a small problem you solved recently, one sentence per part.',
        modelAnswer: 'It was a busy Monday, and I was preparing a client presentation. The problem was that my laptop battery died an hour before the meeting. So I decided to borrow a colleague\'s laptop and open the file from the cloud. In the end, the presentation went smoothly.',
      },
    ],
    speaking: {
      prompt: 'Tell a 60–75 second story about a time something went wrong and you fixed it. Follow the four steps and pause briefly between them.',
      seconds: 75,
    },
    realLife: 'When someone asks "How was your day?", try telling one moment as a four-part mini-story.',
    reviewIds: ['en-w04-l5-p1', 'en-w04-l1-p2'],
    english: {
      examples: [
        { weak: 'So there was this thing, and, like, it went bad, and then it was okay.', better: 'Our booking system crashed during a launch. I called the developer, and we fixed it within an hour.', note: 'Specific problem, specific action.' },
        { weak: 'And then and then and then…', better: 'So I decided to… In the end…', note: 'Story signposts replace "and then".' },
        { weak: 'It was fine, yeah.', better: 'In the end, the client was happy and booked a second shoot.', note: 'Give a concrete result.' },
      ],
      readAloud:
        'It was the day of a big property launch, / and I was in charge of the live stream. / The problem was / that the venue Wi-Fi stopped working. / So I decided to stream from my phone. / In the end, / more people watched than we expected.',
      rewrite: {
        original: 'So, like, the client was angry and stuff, about the video, you know, and I fixed it, basically, and it was okay after.',
        sample: 'The client was unhappy with the first video because the music felt too loud. I remixed the audio that afternoon, and they approved it the next day.',
      },
    },
  },
  {
    ...META,
    id: 'en-w05-l2',
    week: 5,
    order: 22,
    level: 'intermediate',
    topic: 'Storytelling',
    title: 'Setting the scene in two sentences',
    objective: 'Open a story quickly with time, place and context — without a long warm-up.',
    minutes: 12,
    prerequisites: ['en-w05-l1'],
    explanation:
      "Many stories lose listeners at the start because the background is too long. Two sentences are usually enough: when it happened, and what you were doing. Phrases like 'A few months ago' or 'It all started when' pull listeners in. Save extra detail for the parts that matter.",
    vocab: [
      {
        id: 'en-w05-l2-p1',
        target: 'A few months ago, …',
        meaning: 'A simple time opener.',
        example: { target: 'A few months ago, I was asked to film a villa in the mountains.', meaning: 'Opening a story.' },
      },
      {
        id: 'en-w05-l2-p2',
        target: 'At the time, I was …',
        meaning: 'Gives your situation or role back then.',
        example: { target: 'At the time, I was still new to drone filming.', meaning: 'Background.' },
      },
      {
        id: 'en-w05-l2-p3',
        target: 'It all started when …',
        meaning: 'An engaging opening that points to the trigger event.',
        example: { target: 'It all started when a viewer left a comment asking for a kitchen tour.', meaning: 'Hooking the listener.' },
      },
      {
        id: 'en-w05-l2-p4',
        target: 'Picture this: …',
        meaning: 'Invites the listener to imagine a scene; good for videos and talks.',
        example: { target: 'Picture this: forty guests, one microphone, and the power goes out.', meaning: 'Dramatic opening.' },
        register: 'informal',
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w05-l2-q1',
        prompt: 'Which story opening is most efficient?',
        options: [
          'So, okay, let me tell you, this was, um, like, I think in, maybe, spring, or…',
          'Last spring, I was organising my first open house on my own.',
          'There are many stories and this is one of them and it is about a house.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w05-l2-q2',
        prompt: 'Complete: "It all ___ when my manager forwarded me an email."',
        answers: ['started', 'began'],
      },
      {
        kind: 'typed',
        id: 'en-w05-l2-q3',
        prompt: 'Complete: "At the ___, I was working from home."',
        answers: ['time'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w05-l2-q4',
        prompt: 'Write three different two-sentence openings for the same story (e.g. your first job), using three different phrases.',
        modelAnswer: 'A few years ago, I got my first marketing job. At the time, I had never run an ad. / It all started when a friend asked me to help with her bakery\'s page. / Picture this: a brand-new graduate, a tiny budget, and a client who wanted results by Friday.',
      },
    ],
    speaking: {
      prompt: 'Practise three different 2-sentence openings for the same story, then tell the full story (about 60 seconds) using your favourite opening.',
      seconds: 75,
    },
    writing: 'Write the opening two sentences of a story you could use as a video hook on your channel.',
    realLife: 'Watch the first ten seconds of three short videos. How do the creators set the scene?',
    reviewIds: ['en-w05-l1-p1', 'en-w03-l1-p4'],
    english: {
      examples: [
        { weak: 'So this was, I think, um, maybe two or three, no, four months ago, or…', better: 'A few months ago, …', note: 'An approximate time is fine. Precision is not needed here.' },
        { weak: 'Background: I was born, I studied, I worked, and then one day…', better: 'At the time, I was a junior designer.', note: 'Give only the background that matters.' },
        { weak: 'Okay so the story is about a story.', better: 'It all started when our biggest client called on a Sunday.', note: 'Start with the trigger event.' },
      ],
      readAloud:
        'A few months ago, / I was asked to film a house by the lake. / At the time, / I had never used a drone for work. / It all started / with one short phone call.',
      rewrite: {
        original: 'Okay so, um, this is, like, a story from, I don\'t know, maybe last year or before, when I was, you know, doing the job at the old company, the agency one.',
        sample: 'Last year, I was working at a small agency.',
      },
    },
  },
  {
    ...META,
    id: 'en-w05-l3',
    week: 5,
    order: 23,
    level: 'intermediate',
    topic: 'Storytelling',
    title: 'Problem and action: moving the story forward',
    objective: 'Use time markers to tell the middle of a story clearly.',
    minutes: 13,
    prerequisites: ['en-w05-l2'],
    explanation:
      "The middle of a story is where speakers often repeat 'and then'. Time markers such as 'suddenly', 'the first thing I did', 'meanwhile' and 'just as' make the sequence clear and add energy. Use the past simple for main events ('I called') and the past continuous for background ('I was driving').",
    vocab: [
      {
        id: 'en-w05-l3-p1',
        target: 'All of a sudden, …',
        meaning: 'Introduces an unexpected event.',
        example: { target: 'All of a sudden, the client walked in early.', meaning: 'Surprise event.' },
      },
      {
        id: 'en-w05-l3-p2',
        target: 'The first thing I did was …',
        meaning: 'Starts describing your actions in order.',
        example: { target: 'The first thing I did was call the venue manager.', meaning: 'First action.' },
      },
      {
        id: 'en-w05-l3-p3',
        target: 'Meanwhile, …',
        meaning: 'Shows that something happened at the same time.',
        example: { target: 'Meanwhile, my colleague was calming the guests.', meaning: 'Parallel events.' },
      },
      {
        id: 'en-w05-l3-p4',
        target: 'Just as …, …',
        meaning: 'Shows two things happening at almost the same moment.',
        example: { target: 'Just as we started filming, it began to rain.', meaning: 'Bad timing.' },
      },
      {
        id: 'en-w05-l3-p5',
        target: 'Then I realised (that) …',
        meaning: 'Introduces a moment of understanding.',
        example: { target: 'Then I realised the address on the flyer was wrong.', meaning: 'Realisation.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w05-l3-q1',
        prompt: 'Choose the correct verb forms: "I ___ to the site when my phone ___."',
        options: ['drove / was ringing', 'was driving / rang', 'was driving / was ringing'],
        answerIndex: 1,
        explanation: 'Background action = past continuous; interrupting event = past simple.',
      },
      {
        kind: 'typed',
        id: 'en-w05-l3-q2',
        prompt: 'Complete: "___, my colleague was setting up the lights." (at the same time)',
        answers: ['Meanwhile'],
      },
      {
        kind: 'match',
        id: 'en-w05-l3-q3',
        prompt: 'Match the marker to its meaning.',
        pairs: [
          { left: 'All of a sudden', right: 'Something unexpected' },
          { left: 'Meanwhile', right: 'At the same time' },
          { left: 'Just as', right: 'At almost the same moment' },
          { left: 'Then I realised', right: 'A moment of understanding' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w05-l3-q4',
        prompt: "Rewrite with time markers: 'I was filming. And then it rained. And then I covered the camera. And then my friend got umbrellas.'",
        modelAnswer: 'Just as I started filming, it began to rain. The first thing I did was cover the camera. Meanwhile, my friend ran to get umbrellas.',
      },
    ],
    speaking: {
      prompt: 'Tell a story about an unexpected moment (a travel delay, a surprise at work). Focus on the middle: use at least three time markers. About 75 seconds.',
      seconds: 75,
    },
    realLife: 'Listen to a friend tell a story. Notice which time markers they use.',
    reviewIds: ['en-w05-l2-p3', 'en-w05-l1-p3', 'en-w04-l4-p3'],
    english: {
      examples: [
        { weak: 'And then and then the lights went off and then everyone was, like, what?', better: 'All of a sudden, the lights went off. Everyone froze.', note: 'Time marker + short sentence = tension.' },
        { weak: 'I did many things to fix it.', better: 'The first thing I did was restart the router.', note: 'Describe the first action precisely.' },
        { weak: 'At the same time also my colleague did stuff.', better: 'Meanwhile, my colleague contacted the guests.', note: '"Meanwhile" is cleaner.' },
      ],
      readAloud:
        'We were halfway through the viewing. / All of a sudden, / the buyer\'s phone rang. / Meanwhile, / her husband kept asking about the garden. / Then I realised / they were comparing us with another agency.',
      rewrite: {
        original: 'So we were doing the shoot and then, like, the drone, it, you know, did something weird and then I was like, okay, and then I landed it, basically.',
        sample: 'We were in the middle of the shoot when the drone started drifting. The first thing I did was land it safely.',
      },
    },
  },
  {
    ...META,
    id: 'en-w05-l4',
    week: 5,
    order: 24,
    level: 'intermediate',
    topic: 'Storytelling',
    title: 'Ending well: results and lessons',
    objective: 'Finish a story with a clear result and, where useful, a short lesson.',
    minutes: 12,
    prerequisites: ['en-w05-l3'],
    explanation:
      "A story feels complete when the listener knows how it ended. Give the result in one sentence, then — if it fits — add what you learned or what changed afterwards. Stopping cleanly is powerful; you do not need to add 'so yeah' or 'that's it, I guess'.",
    vocab: [
      {
        id: 'en-w05-l4-p1',
        target: 'It turned out (that) …',
        meaning: 'Reveals the real situation or outcome.',
        example: { target: 'It turned out that the buyer had seen our video three times.', meaning: 'Revealing an outcome.' },
      },
      {
        id: 'en-w05-l4-p2',
        target: 'Looking back, …',
        meaning: 'Reflects on the event from today.',
        example: { target: 'Looking back, it was the best mistake I ever made.', meaning: 'Reflection.' },
      },
      {
        id: 'en-w05-l4-p3',
        target: 'What I learned was …',
        meaning: 'States the lesson clearly.',
        example: { target: 'What I learned was to always carry a spare battery.', meaning: 'Lesson.' },
      },
      {
        id: 'en-w05-l4-p4',
        target: 'Since then, …',
        meaning: 'Shows a lasting change.',
        example: { target: 'Since then, I check every link before publishing.', meaning: 'Lasting change.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w05-l4-q1',
        prompt: 'Which is the strongest ending?',
        options: [
          'So yeah, that was it, I guess, kind of.',
          'In the end, we got the keys an hour later. Since then, I always confirm access the day before.',
          'And there was more but I forget.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w05-l4-q2',
        prompt: 'Complete: "It ___ out that the client had sent the wrong address."',
        answers: ['turned'],
      },
      {
        kind: 'typed',
        id: 'en-w05-l4-q3',
        prompt: 'Complete: "___ then, I have kept a checklist for every shoot." (from that time until now)',
        answers: ['Since'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w05-l4-q4',
        prompt: 'Add a result and a lesson to this story: "I sent a proposal to the wrong client by mistake."',
        modelAnswer: 'It turned out the other client liked the idea and asked for a similar proposal. Looking back, it was lucky, but what I learned was to double-check the email address before sending anything.',
      },
    ],
    speaking: {
      prompt: 'Tell a 75-second story about a mistake or surprise. Spend at least 15 seconds on the ending: result + what you learned or what changed.',
      seconds: 75,
    },
    writing: 'Write the last two sentences of a story for a video: a result and a one-line lesson for your viewers.',
    realLife: 'Think of one lesson you learned at work this year and practise saying it in one sentence.',
    reviewIds: ['en-w05-l1-p4', 'en-w05-l3-p5'],
    english: {
      examples: [
        { weak: 'And then, so, it was okay, yeah, so…', better: 'In the end, the event went ahead as planned.', note: 'One finished result sentence.' },
        { weak: 'I learned many things, like, a lot.', better: 'What I learned was to ask questions earlier.', note: 'Pick one lesson and name it.' },
        { weak: 'After that also I do it now.', better: 'Since then, I have done it every time.', note: '"Since then" + present perfect for a lasting change.' },
      ],
      readAloud:
        'It turned out / the buyer had been watching our channel for months. / In the end, / she bought the apartment. / Looking back, / that video was worth every hour of editing.',
      rewrite: {
        original: 'And so, um, at the end it was, like, okay, and I think I learned stuff, like, to be careful, you know, things like that.',
        sample: 'In the end, everything worked out. What I learned was to slow down and check the details.',
      },
    },
  },
  {
    ...META,
    id: 'en-w05-l5',
    week: 5,
    order: 25,
    level: 'intermediate',
    topic: 'Storytelling',
    title: 'Telling a work success story',
    objective: 'Tell a full work story confidently when a colleague or client asks about a project.',
    minutes: 14,
    prerequisites: ['en-w05-l4'],
    explanation:
      "Work stories are useful in meetings, interviews and videos. Use the same four steps, with professional phrases: 'The challenge was…', 'We managed to…', 'The outcome was…'. Share credit with your team where it is true. Keep numbers honest — if you are not sure, describe the result in words.",
    vocab: [
      {
        id: 'en-w05-l5-p1',
        target: 'The challenge was …',
        meaning: 'A professional way to introduce the problem.',
        example: { target: 'The challenge was to sell twenty units before the summer.', meaning: 'Work problem.' },
      },
      {
        id: 'en-w05-l5-p2',
        target: 'We managed to …',
        meaning: 'Describes a successful action that took effort.',
        example: { target: 'We managed to finish the campaign two days early.', meaning: 'Success.' },
      },
      {
        id: 'en-w05-l5-p3',
        target: 'The outcome was …',
        meaning: 'Introduces the result formally.',
        example: { target: 'The outcome was a steady flow of qualified leads.', meaning: 'Result.' },
        register: 'formal',
      },
      {
        id: 'en-w05-l5-p4',
        target: 'I was responsible for … while … handled …',
        meaning: 'Explains your role and shares credit.',
        example: { target: 'I was responsible for the videos, while Hana handled the ad targeting.', meaning: 'Sharing credit.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w05-l5-q1',
        prompt: 'You are not sure of the exact result number. What should you say?',
        options: [
          'Invent a big number to sound impressive',
          'Describe the result honestly in words, e.g. "Enquiries rose noticeably."',
          'Say nothing about the result',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w05-l5-q2',
        prompt: 'Complete: "We ___ to reach the target despite the small budget." (succeeded with effort)',
        answers: ['managed'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w05-l5-q3',
        prompt: 'Write a five-sentence work success story using: The challenge was… / I was responsible for… / We managed to… / The outcome was…',
        modelAnswer: 'Last year, our agency launched a new residential tower. The challenge was that buyers did not know the area well. I was responsible for the neighbourhood videos, while my colleague handled the ads. We managed to publish a video about a different local spot every week. The outcome was a clear increase in viewing requests.',
      },
    ],
    roleplay: [
      {
        id: 'en-w05-l5-n1',
        speaker: 'New colleague',
        target: "I heard the lake-view campaign went really well. What happened?",
        meaning: 'A colleague asks about a project.',
        choices: [
          {
            text: 'Thanks! It was a new development, and the challenge was that nobody knew the area yet.',
            meaning: 'Situation and challenge in one clear sentence.',
            next: 'en-w05-l5-n2',
            ok: true,
            feedback: 'A quick, clear start with the challenge.',
          },
          {
            text: 'Oh, it is a long story, so, um, where do I start, like, there was a lot, you know…',
            meaning: 'No clear start.',
            next: 'en-w05-l5-n2',
            ok: false,
            feedback: 'Start with the situation and challenge — the map of the story helps you begin.',
          },
        ],
      },
      {
        id: 'en-w05-l5-n2',
        speaker: 'New colleague',
        target: 'So what did you do?',
        meaning: 'Asks about the action.',
        choices: [
          {
            text: 'I was responsible for a weekly video series about the neighbourhood, while Omar ran the ads.',
            meaning: 'Clear role, shared credit.',
            next: 'en-w05-l5-n3',
            ok: true,
            feedback: 'Specific action and honest credit-sharing.',
          },
          {
            text: 'I did everything myself. Nobody else helped at all.',
            meaning: 'Takes all the credit.',
            next: 'en-w05-l5-n3',
            ok: false,
            feedback: 'If others helped, mentioning them sounds confident and fair.',
          },
        ],
      },
      {
        id: 'en-w05-l5-n3',
        speaker: 'New colleague',
        target: 'And did it work?',
        meaning: 'Asks about the result.',
        choices: [
          {
            text: 'Yes. The outcome was much more interest from local families. What I learned was that people buy a neighbourhood, not just a flat.',
            meaning: 'Honest result plus a lesson.',
            next: null,
            ok: true,
            feedback: 'A complete ending with a memorable lesson.',
          },
          {
            text: 'Yes, it worked a million percent, we sold every unit in a day.',
            meaning: 'Exaggerated claim.',
            next: null,
            ok: false,
            feedback: 'Avoid exaggeration. An honest result is more convincing.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Tell a 90-second work success story (real, or a project you would like to do). Include your role, the challenge, the action, the outcome and one lesson.',
      seconds: 90,
    },
    realLife: 'Write down two work stories you could use in a meeting or interview. Keep them in your notes.',
    reviewIds: ['en-w05-l1-p2', 'en-w05-l4-p3', 'en-w05-l2-p1', 'en-w02-l2-p4'],
    english: {
      examples: [
        { weak: 'It was a big success, like, amazing, everyone loved it.', better: 'The campaign brought in more qualified leads than any previous launch.', note: 'Describe the success specifically.' },
        { weak: 'We did a lot of hard work and things.', better: 'We managed to film twelve videos in three weeks.', note: '"Managed to" + concrete action.' },
        { weak: 'I made it all.', better: 'I created the videos, and the sales team followed up with every lead.', note: 'Share credit where it is true.' },
      ],
      readAloud:
        'The challenge was simple to explain / but hard to solve: / nobody knew the neighbourhood. / We managed to change that / with one short video a week. / The outcome was / a steady flow of serious buyers.',
      rewrite: {
        original: 'So the project was, like, good, we did a lot of stuff with videos and ads and, you know, people liked it and stuff happened, sales, basically.',
        sample: 'The project succeeded. We created a video series and ran targeted ads, and as a result, sales increased.',
      },
    },
  },
];
