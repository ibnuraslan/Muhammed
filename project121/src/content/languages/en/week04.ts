import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 4 — Linking ideas: reasons, contrast, consequence, sequencing, balanced use of linkers. */
export const EN_WEEK_04: Lesson[] = [
  {
    ...META,
    id: 'en-w04-l1',
    week: 4,
    order: 16,
    level: 'intermediate',
    topic: 'Linking ideas',
    title: "Giving reasons: 'because', 'so' and 'that's why'",
    objective: 'Connect a fact to its reason or result in one clear step.',
    minutes: 12,
    prerequisites: ['en-w03-l5'],
    explanation:
      "Listeners understand faster when you show how ideas connect. 'Because' introduces a reason; 'so' introduces a result. 'That's why' and 'The reason is' are useful in speech because they let you finish one sentence and start a new one. Use one linker per connection — you don't need one in every sentence.",
    vocab: [
      {
        id: 'en-w04-l1-p1',
        target: '… because …',
        meaning: 'Gives a reason inside the same sentence.',
        example: { target: 'We moved the shoot to Sunday because the street is quieter.', meaning: 'Giving a reason.' },
      },
      {
        id: 'en-w04-l1-p2',
        target: '…, so …',
        meaning: 'Gives a result.',
        example: { target: 'The client loved the draft, so we only need small edits.', meaning: 'Showing a result.' },
      },
      {
        id: 'en-w04-l1-p3',
        target: "That's why …",
        meaning: 'Starts a new sentence that explains the result of what you just said.',
        example: { target: "Most of our viewers watch on phones. That's why we film vertically.", meaning: 'Linking across sentences.' },
      },
      {
        id: 'en-w04-l1-p4',
        target: 'The reason is (that) …',
        meaning: 'Introduces a reason clearly, especially after a question.',
        example: { target: 'We paused the ad. The reason is that the form was broken.', meaning: 'Explaining a decision.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w04-l1-q1',
        prompt: 'Choose the correct linker: "The video was too long, ___ we cut it to 45 seconds."',
        options: ['because', 'so', 'although'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w04-l1-q2',
        prompt: 'Fill the gap: "We chose this photographer ___ she knows the area."',
        answers: ['because', 'since', 'as'],
      },
      {
        kind: 'typed',
        id: 'en-w04-l1-q3',
        prompt: 'Complete: "Our audience is mostly local. That\'s ___ we post in the evening."',
        answers: ['why'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w04-l1-q4',
        prompt: 'Explain one decision you made this week using "because" and "that\'s why".',
        modelAnswer: "I started writing my to-do list the night before because my mornings felt rushed. Now I know exactly what to start with. That's why my first hour is more productive.",
      },
    ],
    speaking: {
      prompt: 'Explain three decisions in your work or daily life, each with a reason. Use because, so and that\'s why at least once each. About 60 seconds.',
      seconds: 60,
    },
    realLife: 'When someone asks "why?" today, answer with "The reason is…" and one clear sentence.',
    reviewIds: ['en-w03-l5-p3', 'en-w03-l1-p1'],
    english: {
      examples: [
        { weak: 'We changed the music, because, like, because people said, you know.', better: 'We changed the music because viewers found it distracting.', note: 'One "because", one clear reason.' },
        { weak: 'The price dropped and so and then more people called.', better: 'The price dropped, so more people called.', note: 'Remove the extra "and then".' },
        { weak: 'We film vertical. Phones.', better: "Most viewers use phones. That's why we film vertically.", note: '"That\'s why" makes the link explicit.' },
      ],
      readAloud:
        "We post in the evening / because our viewers are free after work. / Engagement is higher then, / so the algorithm shows our videos to more people. / That's why we keep this schedule.",
      rewrite: {
        original: "So we didn't, like, post yesterday, and that was, you know, because of the thing with the design, basically it wasn't ready.",
        sample: "We didn't post yesterday because the design wasn't ready.",
      },
    },
  },
  {
    ...META,
    id: 'en-w04-l2',
    week: 4,
    order: 17,
    level: 'intermediate',
    topic: 'Linking ideas',
    title: "Showing contrast: 'however', 'although', 'on the other hand'",
    objective: 'Show balance and contrast between two ideas.',
    minutes: 12,
    prerequisites: ['en-w04-l1'],
    explanation:
      "Contrast linkers show that you see both sides. 'But' is fine in speech; 'however' starts a new sentence and sounds a little more formal. 'Although' joins two contrasting ideas in one sentence. 'On the other hand' compares two options. Contrast makes your opinion sound fair and thoughtful.",
    vocab: [
      {
        id: 'en-w04-l2-p1',
        target: 'However, …',
        meaning: 'Starts a new sentence that contrasts with the previous one.',
        example: { target: 'The ad had many views. However, very few people clicked.', meaning: 'Contrasting two facts.' },
      },
      {
        id: 'en-w04-l2-p2',
        target: 'Although …, …',
        meaning: 'Joins two contrasting ideas in one sentence.',
        example: { target: 'Although the flat is small, it feels open.', meaning: 'Contrast within one sentence.' },
      },
      {
        id: 'en-w04-l2-p3',
        target: 'On the other hand, …',
        meaning: 'Introduces the other side of a comparison.',
        example: { target: 'Reels reach more people. On the other hand, longer videos build more trust.', meaning: 'Comparing options.' },
      },
      {
        id: 'en-w04-l2-p4',
        target: 'Even so, …',
        meaning: 'Means "despite that" — the second idea is still true.',
        example: { target: 'The budget is tight. Even so, we can test one new ad.', meaning: 'Despite a limitation.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w04-l2-q1',
        prompt: 'Choose the correct option: "___ it was raining, the open house was busy."',
        options: ['However', 'Although', 'So'],
        answerIndex: 1,
      },
      {
        kind: 'mcq',
        id: 'en-w04-l2-q2',
        prompt: "Which is punctuated correctly?",
        options: [
          'The video is great, however it is long.',
          'The video is great. However, it is a little long.',
          'The video is great however, it is long.',
        ],
        answerIndex: 1,
        explanation: "'However' usually starts a new sentence and is followed by a comma.",
      },
      {
        kind: 'typed',
        id: 'en-w04-l2-q3',
        prompt: 'Complete: "On the other ___, the second option is cheaper."',
        answers: ['hand'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w04-l2-q4',
        prompt: 'Compare two ways of working (e.g. office vs. home) in three sentences using "however" or "on the other hand".',
        modelAnswer: 'Working from the office makes quick questions easy. On the other hand, working from home gives me more time to focus. However, I miss the team energy when I stay home too long.',
      },
    ],
    speaking: {
      prompt: 'Talk for 60 seconds about something with advantages and disadvantages (a city, a social platform, a job). Use at least two contrast linkers.',
      seconds: 60,
    },
    realLife: 'Next time you share an opinion, add one contrasting point with "Although…" to show balance.',
    reviewIds: ['en-w04-l1-p4', 'en-w03-l3-p5'],
    english: {
      examples: [
        { weak: 'It is cheap but but the location is, like, not great.', better: 'It is affordable. However, the location is less convenient.', note: 'Precise words and one linker.' },
        { weak: 'The office is small, but it is nice, but it is far.', better: 'Although the office is small and far, it is pleasant to work in.', note: '"Although" groups the contrast neatly.' },
        { weak: 'Facebook good. YouTube also good.', better: 'Facebook brings quick reach. On the other hand, YouTube keeps videos searchable for longer.', note: 'Show the actual difference.' },
      ],
      readAloud:
        'Although the apartment is on a busy road, / the windows are soundproof. / The kitchen is compact. / However, / it is well-designed. / Even so, / some families may want more space.',
      rewrite: {
        original: 'The campaign was good but also not good, like, the views were high but, you know, nobody really called, so, yeah, mixed.',
        sample: 'The campaign had high views. However, it produced very few calls.',
      },
    },
  },
  {
    ...META,
    id: 'en-w04-l3',
    week: 4,
    order: 18,
    level: 'intermediate',
    topic: 'Linking ideas',
    title: 'Consequences — without stuffing in linkers',
    objective: "Use 'as a result', 'therefore' and 'this means' naturally, and avoid overusing linking words.",
    minutes: 12,
    prerequisites: ['en-w04-l2'],
    explanation:
      "'As a result' and 'therefore' show consequences and suit reports, presentations and emails. 'This means that' is a friendly, spoken alternative. A common mistake is putting a linker in every sentence ('Moreover… Furthermore… Therefore…'), which sounds stiff. Use a linker only where the connection is not already obvious.",
    vocab: [
      {
        id: 'en-w04-l3-p1',
        target: 'As a result, …',
        meaning: 'Introduces a consequence; neutral, works in speech and writing.',
        example: { target: 'We added subtitles. As a result, people watched for longer.', meaning: 'Stating a consequence.' },
      },
      {
        id: 'en-w04-l3-p2',
        target: 'Therefore, …',
        meaning: 'A formal "so"; best in emails, reports and presentations.',
        example: { target: 'The venue is fully booked. Therefore, we propose a new date.', meaning: 'Formal consequence.' },
        register: 'formal',
      },
      {
        id: 'en-w04-l3-p3',
        target: 'This means (that) …',
        meaning: 'Explains what a fact implies, in a conversational way.',
        example: { target: 'The developer extended the deadline. This means we have time for one more video.', meaning: 'Explaining implications.' },
      },
      {
        id: 'en-w04-l3-p4',
        target: 'For this reason, …',
        meaning: 'Links a decision back to the reason you just gave.',
        example: { target: 'Many buyers are relocating from abroad. For this reason, we offer video calls.', meaning: 'Justifying a decision.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w04-l3-q1',
        prompt: 'Which paragraph uses linkers naturally?',
        options: [
          'Moreover, we posted. Furthermore, it was Monday. Therefore, it worked. Additionally, we are happy.',
          'We posted on Monday morning. As a result, the video reached people on their commute.',
          'Therefore we posted, as a result Monday, consequently good.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w04-l3-q2',
        prompt: 'Complete: "As a ___, the event moved online."',
        answers: ['result', 'consequence'],
      },
      {
        kind: 'mcq',
        id: 'en-w04-l3-q3',
        prompt: "Where does 'Therefore' fit best?",
        options: ['A casual chat with a friend', 'A formal proposal email', 'A text message with emojis'],
        answerIndex: 1,
      },
      {
        kind: 'selfcheck',
        id: 'en-w04-l3-q4',
        prompt: "Remove unnecessary linkers: 'Firstly, I woke up. Moreover, I had breakfast. Furthermore, I went to work. Therefore, I arrived.'",
        modelAnswer: 'I woke up, had breakfast and went to work. I arrived on time.',
      },
    ],
    speaking: {
      prompt: 'Explain a change at work or home and its consequences for 60–75 seconds. Use "as a result" or "this means" once or twice — not in every sentence.',
      seconds: 75,
    },
    writing: 'Write a four-sentence email update about a delay. Use "therefore" once.',
    realLife: 'Read an email you have written. If every sentence starts with a linker, remove half of them.',
    reviewIds: ['en-w04-l1-p3', 'en-w04-l2-p1', 'en-w03-l4-p1'],
    english: {
      examples: [
        { weak: 'Moreover, the price. Furthermore, the size. Therefore, buy.', better: 'The price is fair and the rooms are generous. This means it is good value for families.', note: 'One linker, real reasoning.' },
        { weak: 'It rained, therefore consequently the shoot was cancelled as a result.', better: 'It rained, so we cancelled the shoot.', note: 'One linker is enough.' },
        { weak: 'The page was slow so so people left.', better: 'The page loaded slowly. As a result, many visitors left early.', note: 'Split, then link once.' },
      ],
      readAloud:
        'The building is close to two universities. / For this reason, / we are targeting students and young professionals. / This means / our videos should be short, / fast and mobile-friendly.',
      rewrite: {
        original: 'Furthermore, moreover, the client wants changes. Therefore, as a result, consequently we need more time, so the deadline, basically, moves.',
        sample: 'The client wants changes, so we need more time. As a result, the deadline will move.',
      },
    },
  },
  {
    ...META,
    id: 'en-w04-l4',
    week: 4,
    order: 19,
    level: 'intermediate',
    topic: 'Linking ideas',
    title: 'Ordering points in a short explanation',
    objective: 'Organise two or three points with clear signposts and a short wrap-up.',
    minutes: 13,
    prerequisites: ['en-w04-l3'],
    explanation:
      "When you have several points, a few signposts help the listener follow: 'To begin with', 'On top of that', 'Finally'. Then close with 'Overall' to give the big picture. This structure works for answering 'Why do you like…?', explaining a choice to a client, or speaking on camera.",
    vocab: [
      {
        id: 'en-w04-l4-p1',
        target: 'To begin with, …',
        meaning: 'Introduces your first point.',
        example: { target: 'To begin with, the location is ideal for commuters.', meaning: 'First point.' },
      },
      {
        id: 'en-w04-l4-p2',
        target: 'On top of that, …',
        meaning: 'Adds a further point (informal, friendly).',
        example: { target: 'On top of that, the building has a gym and a pool.', meaning: 'Adding a point.' },
      },
      {
        id: 'en-w04-l4-p3',
        target: 'Finally, …',
        meaning: 'Signals the last point.',
        example: { target: 'Finally, the price includes two parking spaces.', meaning: 'Last point.' },
      },
      {
        id: 'en-w04-l4-p4',
        target: 'Overall, …',
        meaning: 'Gives the big-picture conclusion.',
        example: { target: 'Overall, it is a strong option for a young family.', meaning: 'Concluding.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w04-l4-q1',
        prompt: 'Which signpost introduces a conclusion?',
        options: ['To begin with', 'On top of that', 'Overall'],
        answerIndex: 2,
      },
      {
        kind: 'typed',
        id: 'en-w04-l4-q2',
        prompt: 'Complete: "On ___ of that, the rent is lower than nearby flats."',
        answers: ['top'],
      },
      {
        kind: 'match',
        id: 'en-w04-l4-q3',
        prompt: 'Match each signpost to its job.',
        pairs: [
          { left: 'To begin with', right: 'First point' },
          { left: 'On top of that', right: 'Extra point' },
          { left: 'Finally', right: 'Last point' },
          { left: 'Overall', right: 'Big-picture conclusion' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w04-l4-q4',
        prompt: 'Explain why you like your city (or a city you know) with three points and a conclusion.',
        modelAnswer: 'To begin with, the food is excellent and affordable. On top of that, the people are friendly. Finally, the coast is only an hour away. Overall, it is an easy place to enjoy life.',
      },
    ],
    speaking: {
      prompt: 'A client asks: "Why should I consider this neighbourhood?" Answer in 60–75 seconds with three signposted points and an "Overall" conclusion.',
      seconds: 75,
    },
    realLife: 'Use "To begin with… Finally… Overall…" when giving a recommendation to a friend or colleague this week.',
    reviewIds: ['en-w04-l3-p3', 'en-w03-l2-p5'],
    english: {
      examples: [
        { weak: 'There is the gym and also, like, the pool, and also the parking, and also…', better: 'To begin with, there is a gym. On top of that, there is a pool. Finally, parking is included.', note: 'Signposts replace endless "and also".' },
        { weak: 'So yeah, it is good, overall, I mean.', better: 'Overall, it is excellent value.', note: 'Make the conclusion a full, confident sentence.' },
        { weak: 'First the price and the location and the schools.', better: 'There are three advantages: the price, the location and the schools.', note: 'Announce the number, then list.' },
      ],
      readAloud:
        'There are three reasons / families choose this area. / To begin with, / the schools have a strong reputation. / On top of that, / there are several parks. / Finally, / the commute is short. / Overall, / it is a practical place to live.',
      rewrite: {
        original: 'Um, I like the job because of the people, and also the, like, the projects, and also I learn, and also it is near, so yeah.',
        sample: 'I like my job for three reasons: the people, the projects and how much I learn. On top of that, it is close to home.',
      },
    },
  },
  {
    ...META,
    id: 'en-w04-l5',
    week: 4,
    order: 20,
    level: 'intermediate',
    topic: 'Linking ideas',
    title: 'Explaining a change to your manager',
    objective: 'Combine precise words and linkers to explain a decision clearly and calmly.',
    minutes: 14,
    prerequisites: ['en-w04-l4'],
    explanation:
      "This review lesson brings weeks 3 and 4 together. When explaining a change, use a simple order: what changed, why, and what it means. Precise words show you understand the details; linkers show the logic. Speak at a steady pace and finish each point before starting the next.",
    vocab: [
      {
        id: 'en-w04-l5-p1',
        target: "We've decided to …",
        meaning: 'Announces a decision clearly.',
        example: { target: "We've decided to pause the carousel ads.", meaning: 'Announcing a change.' },
      },
      {
        id: 'en-w04-l5-p2',
        target: 'The main reason is …',
        meaning: 'Gives the key reason first.',
        example: { target: 'The main reason is that they cost more per enquiry.', meaning: 'Main reason.' },
      },
      {
        id: 'en-w04-l5-p3',
        target: 'Going forward, …',
        meaning: 'Introduces what will happen from now on.',
        example: { target: 'Going forward, we will focus on short video ads.', meaning: 'Future plan.' },
        register: 'formal',
      },
      {
        id: 'en-w04-l5-p4',
        target: "I'm happy to go into more detail.",
        meaning: 'Offers more information without overloading the first answer.',
        example: { target: "That's the summary. I'm happy to go into more detail.", meaning: 'Offering detail.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w04-l5-q1',
        prompt: 'What is a clear order for explaining a change?',
        options: ['Why → feelings → what', 'What changed → why → what it means', 'Details → apology → what'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w04-l5-q2',
        prompt: 'Complete: "Going ___, we will post three times a week."',
        answers: ['forward'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w04-l5-q3',
        prompt: 'Write a four-sentence explanation of a change using: We\'ve decided to… / The main reason is… / As a result… / Going forward…',
        modelAnswer: "We've decided to move our weekly live stream from Friday to Wednesday. The main reason is that Friday attendance has been low. As a result, more agents should be able to join. Going forward, we will announce each topic two days in advance.",
      },
    ],
    roleplay: [
      {
        id: 'en-w04-l5-n1',
        speaker: 'Manager',
        target: "I noticed the Facebook ads changed this week. What's going on?",
        meaning: 'Your manager asks about a change.',
        choices: [
          {
            text: "We've decided to replace the photo ads with short video ads.",
            meaning: 'States the change clearly.',
            next: 'en-w04-l5-n2',
            ok: true,
            feedback: 'Direct: the manager immediately knows what changed.',
          },
          {
            text: 'So, like, there were some things with the ads, and stuff, and we did some changes, you know.',
            meaning: 'Vague.',
            next: 'en-w04-l5-n2',
            ok: false,
            feedback: 'Name the exact change in one sentence.',
          },
        ],
      },
      {
        id: 'en-w04-l5-n2',
        speaker: 'Manager',
        target: 'Why?',
        meaning: 'The manager asks for the reason.',
        choices: [
          {
            text: 'The main reason is cost. The photo ads brought in enquiries. However, each one cost noticeably more than with video.',
            meaning: 'Main reason with contrast and precise degree word.',
            next: 'en-w04-l5-n3',
            ok: true,
            feedback: 'Clear reason, precise comparison.',
          },
          {
            text: 'Because because they were not very very good.',
            meaning: 'Imprecise.',
            next: 'en-w04-l5-n3',
            ok: false,
            feedback: "Say in what way they were not good — for example, 'too expensive per enquiry'.",
          },
        ],
      },
      {
        id: 'en-w04-l5-n3',
        speaker: 'Manager',
        target: 'Okay. What does this mean for the budget?',
        meaning: 'The manager asks about consequences.',
        choices: [
          {
            text: "The budget stays the same. This means we should get more enquiries for the same spend. I'm happy to go into more detail.",
            meaning: 'Consequence and an offer of detail.',
            next: 'en-w04-l5-n4',
            ok: true,
            feedback: 'You explained the impact and offered more detail without overloading.',
          },
          {
            text: 'Therefore, moreover, consequently, the budget, furthermore, is fine.',
            meaning: 'Stuffed with linkers.',
            next: 'en-w04-l5-n4',
            ok: false,
            feedback: 'Too many linkers. One is enough: "This means…".',
          },
        ],
      },
      {
        id: 'en-w04-l5-n4',
        speaker: 'Manager',
        target: 'Sounds sensible. Keep me posted.',
        meaning: 'The manager approves.',
        choices: [
          {
            text: "Will do. I'll send you the results next Friday.",
            meaning: 'Confirms a next step.',
            next: null,
            ok: true,
            feedback: 'A clear, finished close with a specific commitment.',
          },
          {
            text: 'Yeah, okay, so, I mean, yeah.',
            meaning: 'Unfinished.',
            next: null,
            ok: false,
            feedback: 'End with a concrete next step.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Explain a real or imagined change at work to your manager for 75 seconds: what changed, why, what it means, and what happens next.',
      seconds: 75,
    },
    realLife: 'Next time you report a change, use the order: what → why → what it means.',
    reviewIds: ['en-w04-l1-p4', 'en-w04-l3-p3', 'en-w03-l4-p1', 'en-w03-l5-p4'],
    english: {
      examples: [
        { weak: 'We changed stuff because reasons.', better: "We've switched to video ads because they cost less per enquiry.", note: 'Precise change, precise reason.' },
        { weak: 'And so it will maybe be better, I think, probably.', better: 'This means we should see more enquiries for the same budget.', note: 'One confident consequence sentence.' },
        { weak: 'Okay, that is all, I guess, maybe more later.', better: "That's the summary. I'm happy to go into more detail.", note: 'Close and offer detail.' },
      ],
      readAloud:
        "We've decided to film all tours vertically. / The main reason is / that most viewers watch on their phones. / As a result, / the videos will fill the screen. / Going forward, / we'll also add captions to every video.",
      rewrite: {
        original: 'So we kind of changed the posting thing, because, you know, the times were not good and stuff, so now it is, like, different times, basically evenings.',
        sample: "We've moved our posting time to the evening because our earlier posts got little engagement.",
      },
    },
  },
];
