import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 11 — Persuasion and presenting: ethical persuasion, elevator pitch, objections, openings/closings, transitions. */
export const EN_WEEK_11: Lesson[] = [
  {
    ...META,
    id: 'en-w11-l1',
    week: 11,
    order: 51,
    level: 'upper-intermediate',
    topic: 'Persuasion and presenting',
    title: 'Ethical persuasion: benefits, not pressure',
    objective: "Persuade by connecting features to the listener's real needs — without pressure or exaggeration.",
    minutes: 13,
    prerequisites: ['en-w10-l5'],
    explanation:
      "Ethical persuasion helps people make a good decision for themselves. Link each feature to a benefit that matters to them ('This means you can…'), be honest about limits, and give people time. Pressure tactics such as false urgency or exaggeration may work once, but they destroy trust. Clear, honest benefits are both kinder and more effective over time.",
    vocab: [
      {
        id: 'en-w11-l1-p1',
        target: 'This means you can …',
        meaning: 'Turns a feature into a benefit for the listener.',
        example: { target: 'The flat has a second bedroom. This means you can have a quiet home office.', meaning: 'Feature → benefit.' },
      },
      {
        id: 'en-w11-l1-p2',
        target: 'What this gives you is …',
        meaning: 'Highlights the value of a feature.',
        example: { target: 'What this gives you is a shorter commute and more time with your family.', meaning: 'Value.' },
      },
      {
        id: 'en-w11-l1-p3',
        target: 'To be honest, the one drawback is …',
        meaning: 'Shares a limitation openly, which builds trust.',
        example: { target: 'To be honest, the one drawback is the street parking.', meaning: 'Honest limitation.' },
      },
      {
        id: 'en-w11-l1-p4',
        target: 'Take your time to think it over.',
        meaning: 'Removes pressure and respects the decision.',
        example: { target: "There's no rush. Take your time to think it over.", meaning: 'No pressure.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w11-l1-q1',
        prompt: 'Which statement is ethical persuasion?',
        options: [
          'Buy now — this offer disappears in ten minutes! (not true)',
          'The building has solar panels. This means your electricity bills should be lower.',
          'Everyone else has already bought one; you will regret it forever.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'match',
        id: 'en-w11-l1-q2',
        prompt: 'Match the feature to a benefit.',
        pairs: [
          { left: 'Near the metro', right: 'This means you can leave the car at home.' },
          { left: 'South-facing living room', right: 'What this gives you is natural light all day.' },
          { left: 'Storage room', right: 'This means you can keep the flat clutter-free.' },
          { left: 'Gated community', right: 'What this gives you is extra peace of mind.' },
        ],
      },
      {
        kind: 'typed',
        id: 'en-w11-l1-q3',
        prompt: 'Complete: "Take your time to think it ___."',
        answers: ['over', 'through'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w11-l1-q4',
        prompt: 'Describe a product or property you know with two feature → benefit sentences and one honest drawback.',
        modelAnswer: 'The apartment is on the top floor. What this gives you is an open view and no neighbours above. It also has a large kitchen, which means you can cook for the whole family. To be honest, the one drawback is that the lift is small.',
      },
    ],
    speaking: {
      prompt: 'Persuade a friend or client (imaginary) to try something you believe in — a neighbourhood, a product, a habit — for 90 seconds. Use at least two "This means you can…" benefits, one honest drawback, and end without pressure.',
      seconds: 90,
    },
    realLife: 'In your next post or ad, rewrite one feature as a benefit using "This means you can…".',
    reviewIds: ['en-w08-l3-p2', 'en-w09-l5-p3', 'en-w07-l1-p3'],
    english: {
      examples: [
        { weak: 'It has a big balcony. Buy it.', better: 'It has a big balcony. This means you can eat outside on summer evenings.', note: 'Feature → benefit.' },
        { weak: 'Last chance! Only today! Hurry!', better: 'The viewing slots this week are on Thursday and Saturday.', note: 'Real information, not false urgency.' },
        { weak: 'It is perfect, no problems.', better: 'To be honest, the one drawback is the small second bedroom.', note: 'Honesty increases trust.' },
      ],
      readAloud:
        "The house is a short walk from two schools. / This means your children can walk there safely. / What this gives you / is calmer mornings. / To be honest, / the one drawback is the small garden. / Take your time to think it over.",
      rewrite: {
        original: 'You have to buy this now, it is amazing, the best, really, everyone wants it, so, like, quick, before it is gone, you know?',
        sample: 'This apartment has a great location and a modern kitchen. There is strong interest, so if you like it, I would suggest booking a viewing soon.',
      },
    },
  },
  {
    ...META,
    id: 'en-w11-l2',
    week: 11,
    order: 52,
    level: 'upper-intermediate',
    topic: 'Persuasion and presenting',
    title: 'Your 30-second elevator pitch',
    objective: 'Introduce yourself or your service in 30 seconds: who you help, how, and why it matters.',
    minutes: 14,
    prerequisites: ['en-w11-l1'],
    explanation:
      "An elevator pitch is a short, prepared introduction you can use at events, on calls or at the start of a video. A simple formula: 'I help [who] to [do what], so that [benefit].' Add one thing that makes you different and finish with a friendly question or next step. Practise it until it feels natural, not memorised word for word.",
    vocab: [
      {
        id: 'en-w11-l2-p1',
        target: 'I help … to …, so that …',
        meaning: 'The core pitch formula: audience, action, benefit.',
        example: { target: 'I help property developers to reach local buyers online, so that their units sell faster.', meaning: 'Pitch.' },
      },
      {
        id: 'en-w11-l2-p2',
        target: 'What makes my approach different is …',
        meaning: 'States your unique angle.',
        example: { target: 'What makes my approach different is that I film real residents, not actors.', meaning: 'Differentiator.' },
      },
      {
        id: 'en-w11-l2-p3',
        target: 'Would it be useful if …?',
        meaning: 'A soft, non-pushy invitation to a next step.',
        example: { target: 'Would it be useful if I sent you a couple of examples?', meaning: 'Soft next step.' },
      },
      {
        id: 'en-w11-l2-p4',
        target: "Let's stay in touch.",
        meaning: 'A friendly close at events.',
        example: { target: "It was great meeting you. Let's stay in touch.", meaning: 'Closing.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w11-l2-q1',
        prompt: 'Which pitch follows the formula best?',
        options: [
          'I do marketing, many things, videos, ads, everything.',
          'I help small estate agencies to get more enquiries from Facebook, so that they spend less on portals.',
          'Marketing is very important nowadays in the modern world.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w11-l2-q2',
        prompt: 'Complete: "Would it be ___ if I shared a short case study?"',
        answers: ['useful', 'helpful'],
      },
      {
        kind: 'typed',
        id: 'en-w11-l2-q3',
        prompt: 'Complete: "Let\'s stay in ___."',
        answers: ['touch'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w11-l2-q4',
        prompt: 'Write your own 30-second elevator pitch (3–4 sentences).',
        modelAnswer: "I help real-estate companies to tell the story of their projects through short videos, so that buyers feel connected before they visit. What makes my approach different is that every video focuses on daily life in the neighbourhood. Would it be useful if I sent you a couple of examples?",
      },
    ],
    speaking: {
      prompt: 'Deliver your elevator pitch three times, aiming for about 30 seconds each time. Make each version slightly more natural. Pause after the "so that…" part to let the benefit land.',
      seconds: 90,
    },
    writing: 'Write two versions of your pitch: one for a business event and one for the start of a video on your channel.',
    realLife: 'Use your pitch the next time someone asks what you do — or as your channel or profile description.',
    reviewIds: ['en-w01-l5-p2', 'en-w11-l1-p1', 'en-w07-l1-p1'],
    english: {
      examples: [
        { weak: 'I am a marketing person, I do many things.', better: 'I help agencies to sell homes faster with short videos.', note: 'Who + what + result.' },
        { weak: 'We are the best and number one.', better: 'What makes my approach different is that every video is shot on location by the agent.', note: 'Specific, not boastful.' },
        { weak: 'So you will buy from me, yes?', better: 'Would it be useful if I sent you an example?', note: 'A gentle next step.' },
      ],
      readAloud:
        "I help small agencies / to win more local buyers on social media, / so that they rely less on paid portals. / What makes my approach different / is that every video tells a real story. / Would it be useful / if I sent you an example?",
      rewrite: {
        original: 'So, um, I am, like, a marketing guy, I do videos and stuff for companies, property ones mostly, and, you know, it helps them, I think, sell stuff.',
        sample: 'I help property companies sell faster with short, story-driven videos.',
      },
    },
  },
  {
    ...META,
    id: 'en-w11-l3',
    week: 11,
    order: 53,
    level: 'upper-intermediate',
    topic: 'Persuasion and presenting',
    title: 'Handling objections respectfully',
    objective: 'Respond to doubts and objections with empathy, information and options.',
    minutes: 14,
    prerequisites: ['en-w11-l2'],
    explanation:
      "Objections ('It's too expensive', 'I'm not sure') are a normal part of any decision. Do not argue or push. First acknowledge the concern, then ask a question to understand it, then offer information or an option. Sometimes the honest answer is that it is not the right fit — that is fine, and it builds your reputation.",
    vocab: [
      {
        id: 'en-w11-l3-p1',
        target: 'I completely understand.',
        meaning: 'Acknowledges a concern sincerely.',
        example: { target: 'I completely understand. It is a big decision.', meaning: 'Acknowledging.' },
      },
      {
        id: 'en-w11-l3-p2',
        target: 'Can I ask what … is based on?',
        meaning: 'Explores the reason behind an objection.',
        example: { target: 'Can I ask what your budget is based on?', meaning: 'Exploring.' },
      },
      {
        id: 'en-w11-l3-p3',
        target: 'Would it help if …?',
        meaning: 'Offers an option that may solve the concern.',
        example: { target: 'Would it help if we started with a smaller package?', meaning: 'Offering an option.' },
      },
      {
        id: 'en-w11-l3-p4',
        target: 'What would make this work for you?',
        meaning: 'Invites the other person to suggest a solution.',
        example: { target: 'What would make this work for you?', meaning: 'Collaborative question.' },
      },
      {
        id: 'en-w11-l3-p5',
        target: "If it's not the right fit, that's absolutely fine.",
        meaning: 'Removes pressure honestly.',
        example: { target: "If it's not the right fit, that's absolutely fine. I can suggest other options.", meaning: 'No pressure.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w11-l3-q1',
        prompt: 'Client: "Your video package is too expensive." Best first response?',
        options: ['No, it is cheap.', 'I completely understand. Can I ask what you are comparing it with?', 'Then goodbye.'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w11-l3-q2',
        prompt: 'Complete: "Would it ___ if we split the payment into two parts?"',
        answers: ['help'],
      },
      {
        kind: 'typed',
        id: 'en-w11-l3-q3',
        prompt: 'Complete: "What would make this ___ for you?"',
        answers: ['work'],
      },
    ],
    roleplay: [
      {
        id: 'en-w11-l3-n1',
        speaker: 'Small business owner',
        target: "I like your video idea, but honestly, I'm not sure social media works for my business.",
        meaning: 'A potential client raises a doubt.',
        choices: [
          {
            text: 'I completely understand. Can I ask what your experience with social media has been so far?',
            meaning: 'Acknowledges and explores.',
            next: 'en-w11-l3-n2',
            ok: true,
            feedback: 'Empathy plus a question — you learn the real concern.',
          },
          {
            text: 'Social media works for everyone, trust me, 100 percent.',
            meaning: 'Dismisses and over-promises.',
            next: 'en-w11-l3-n2',
            ok: false,
            feedback: 'Avoid absolute claims. Explore the concern first.',
          },
        ],
      },
      {
        id: 'en-w11-l3-n2',
        speaker: 'Small business owner',
        target: 'We tried posting for a month and got almost no customers from it.',
        meaning: 'The real concern appears.',
        choices: [
          {
            text: "That makes sense — a month of posting with no results is frustrating. Would it help if we started with a small, two-week test with a clear goal?",
            meaning: 'Empathy and a low-risk option.',
            next: 'en-w11-l3-n3',
            ok: true,
            feedback: 'A low-risk option respects the client\'s experience.',
          },
          {
            text: 'You probably did it wrong.',
            meaning: 'Blames the client.',
            next: 'en-w11-l3-n3',
            ok: false,
            feedback: 'Blaming the client damages trust. Acknowledge and offer an option.',
          },
        ],
      },
      {
        id: 'en-w11-l3-n3',
        speaker: 'Small business owner',
        target: "Maybe. But I can't spend much right now.",
        meaning: 'A budget concern.',
        choices: [
          {
            text: "Understood. What would make this work for you? And if it's not the right time, that's absolutely fine.",
            meaning: 'Collaborative and pressure-free.',
            next: 'en-w11-l3-n4',
            ok: true,
            feedback: 'Respectful — the client stays in control.',
          },
          {
            text: 'If you don\'t do it now, your business will fail.',
            meaning: 'Fear-based pressure.',
            next: 'en-w11-l3-n4',
            ok: false,
            feedback: 'Fear tactics are manipulative. Offer choices instead.',
          },
        ],
      },
      {
        id: 'en-w11-l3-n4',
        speaker: 'Small business owner',
        target: "If you could do one video as a test, I'd consider it.",
        meaning: 'The client suggests a compromise.',
        choices: [
          {
            text: "That sounds like a fair start. I'll send you a simple proposal for one video by Wednesday.",
            meaning: 'Accepts and commits to a next step.',
            next: null,
            ok: true,
            feedback: 'A clear, honest next step.',
          },
          {
            text: 'Hmm, okay, maybe, I will see, I don\'t know.',
            meaning: 'Unclear.',
            next: null,
            ok: false,
            feedback: 'Confirm a concrete next step.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Respond aloud to three objections (about 30 seconds each): "It\'s too expensive", "I need to think about it", and "I\'m happy with my current agency". Acknowledge, explore, offer an option, and remove pressure.',
      seconds: 90,
    },
    realLife: 'Next time someone says "no" or "I\'m not sure", respond first with "I completely understand" and a question.',
    reviewIds: ['en-w07-l4-p4', 'en-w10-l2-p4', 'en-w11-l1-p4'],
    english: {
      examples: [
        { weak: 'No, no, you are wrong, it is cheap.', better: 'I completely understand. Can I ask what you are comparing it with?', note: 'Explore instead of arguing.' },
        { weak: 'You must decide today.', better: "Take your time. If it's not the right fit, that's absolutely fine.", note: 'Remove pressure.' },
        { weak: 'There is nothing I can do.', better: 'Would it help if we started with a smaller package?', note: 'Offer an option.' },
      ],
      readAloud:
        "I completely understand. / It's a big decision. / Can I ask what's worrying you most? / Would it help / if we started with a single video? / And if it's not the right fit, / that's absolutely fine.",
      rewrite: {
        original: 'No, but, like, you have to understand, it is really good, everybody uses it, so, you know, you should just do it, basically, it is not expensive.',
        sample: 'I understand the concern about price. Would it help if I explained what is included, or if we started with a smaller option?',
      },
    },
  },
  {
    ...META,
    id: 'en-w11-l4',
    week: 11,
    order: 54,
    level: 'upper-intermediate',
    topic: 'Persuasion and presenting',
    title: 'Opening and closing a short presentation',
    objective: 'Open a presentation with a clear purpose and close it with a summary and a call to action.',
    minutes: 14,
    prerequisites: ['en-w11-l3'],
    explanation:
      "The opening and closing are the parts people remember most, and they are the easiest to prepare. A strong opening: greet, state the topic, and say what the audience will get. A strong closing: summarise the key points, give one next step, and invite questions. Learn these lines well; then the middle feels easier.",
    vocab: [
      {
        id: 'en-w11-l4-p1',
        target: "Today I'm going to talk about …",
        meaning: 'States the topic clearly.',
        example: { target: "Today I'm going to talk about our plan for the spring launch.", meaning: 'Topic.' },
      },
      {
        id: 'en-w11-l4-p2',
        target: "By the end, you'll know …",
        meaning: 'Tells the audience what they will gain.',
        example: { target: "By the end, you'll know exactly what we need from each team.", meaning: 'Promise.' },
      },
      {
        id: 'en-w11-l4-p3',
        target: 'To wrap up, …',
        meaning: 'Signals the conclusion.',
        example: { target: 'To wrap up, we have three priorities for next month.', meaning: 'Conclusion.' },
      },
      {
        id: 'en-w11-l4-p4',
        target: 'What I would ask you to do is …',
        meaning: 'A clear call to action for the audience.',
        example: { target: 'What I would ask you to do is send me your feedback by Friday.', meaning: 'Call to action.' },
      },
      {
        id: 'en-w11-l4-p5',
        target: "Thank you. I'm happy to take any questions.",
        meaning: 'A clean final line that opens Q&A.',
        example: { target: "That's everything. Thank you. I'm happy to take any questions.", meaning: 'Final line.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w11-l4-q1',
        prompt: 'Which is the strongest opening?',
        options: [
          "Okay, um, so, I guess I'll start, sorry, this is not very good…",
          "Good morning, everyone. Today I'm going to talk about our video results. By the end, you'll know which format to use next quarter.",
          'Slide one. Slide two. Slide three.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w11-l4-q2',
        prompt: 'Complete: "To ___ up, the campaign met its main goal."',
        answers: ['wrap', 'sum'],
      },
      {
        kind: 'match',
        id: 'en-w11-l4-q3',
        prompt: 'Match each line to its place in the presentation.',
        pairs: [
          { left: "Today I'm going to talk about …", right: 'Opening: topic' },
          { left: "By the end, you'll know …", right: 'Opening: benefit' },
          { left: 'To wrap up, …', right: 'Closing: summary' },
          { left: "I'm happy to take any questions.", right: 'Closing: Q&A' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w11-l4-q4',
        prompt: 'Write an opening (2–3 sentences) and a closing (3 sentences) for a short presentation about a topic from your work.',
        modelAnswer: "Opening: Good afternoon, everyone. Today I'm going to talk about our new video series for the harbour project. By the end, you'll know the schedule and what we need from sales. Closing: To wrap up, we film in May and launch in June. What I would ask you to do is share one customer question with me each week. Thank you — I'm happy to take any questions.",
      },
    ],
    speaking: {
      prompt: 'Deliver only the opening and closing of a short presentation (90 seconds total). Stand up if you can, speak slowly in the first sentence, and pause before "To wrap up".',
      seconds: 90,
    },
    realLife: 'Before your next presentation or long video, write your first and last three sentences in full.',
    reviewIds: ['en-w08-l1-p5', 'en-w07-l5-p1', 'en-w06-l3-p4'],
    english: {
      examples: [
        { weak: "Sorry, I'm not good at this, so, um, let's see…", better: "Good morning. Today I'm going to talk about our spring campaign.", note: 'Start without apologising.' },
        { weak: 'And yeah, that is it, I think. Finished.', better: 'To wrap up, we have two priorities: speed and quality.', note: 'Summarise instead of fading out.' },
        { weak: 'Any questions? No? Okay bye.', better: "Thank you. I'm happy to take any questions.", note: 'Pause after asking — give people time.' },
      ],
      readAloud:
        "Good morning, everyone. / Today I'm going to talk about our results from last quarter. / By the end, / you'll know what worked / and what we will change. / … / To wrap up, / short videos worked best. / What I would ask you to do / is share your ideas by Friday. / Thank you.",
      rewrite: {
        original: 'Okay so hi, um, I will, like, talk now, about, you know, the campaign stuff, and, um, yeah, let\'s just start I guess, sorry.',
        sample: "Hello, everyone. Today I'm going to talk about our campaign results and what we learned.",
      },
    },
  },
  {
    ...META,
    id: 'en-w11-l5',
    week: 11,
    order: 55,
    level: 'upper-intermediate',
    topic: 'Persuasion and presenting',
    title: 'Natural transitions between points',
    objective: 'Move smoothly between sections of a talk with natural transition phrases.',
    minutes: 13,
    prerequisites: ['en-w11-l4'],
    explanation:
      "Transitions are signposts that tell your audience where you are going. They give you a natural place to pause, breathe and look at your notes. 'Let's move on to…' and 'That brings me to…' sound natural in meetings and videos. Use one transition per section — more than that can sound mechanical.",
    vocab: [
      {
        id: 'en-w11-l5-p1',
        target: "Let's move on to …",
        meaning: 'Moves to the next topic.',
        example: { target: "Let's move on to the budget.", meaning: 'Transition.' },
      },
      {
        id: 'en-w11-l5-p2',
        target: 'That brings me to …',
        meaning: 'Links the previous point to the next one logically.',
        example: { target: 'That brings me to our biggest challenge: timing.', meaning: 'Logical transition.' },
      },
      {
        id: 'en-w11-l5-p3',
        target: 'Let me give you an example.',
        meaning: 'Introduces an illustration.',
        example: { target: 'Let me give you an example from last month.', meaning: 'Example transition.' },
      },
      {
        id: 'en-w11-l5-p4',
        target: 'Going back to …',
        meaning: 'Returns to an earlier point.',
        example: { target: 'Going back to the timeline, we have two weeks left.', meaning: 'Returning.' },
      },
      {
        id: 'en-w11-l5-p5',
        target: 'On a related note, …',
        meaning: 'Adds a connected point.',
        example: { target: 'On a related note, the drone licence needs renewing.', meaning: 'Related point.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w11-l5-q1',
        prompt: 'You finished talking about results and want to talk about next steps. Which transition fits?',
        options: ['Going back to …', "That brings me to next steps.", 'Let me give you an example.'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w11-l5-q2',
        prompt: 'Complete: "Let\'s move ___ to the timeline."',
        answers: ['on'],
      },
      {
        kind: 'typed',
        id: 'en-w11-l5-q3',
        prompt: 'Complete: "___ back to the budget, we have some flexibility."',
        answers: ['Going', 'Coming', 'Getting'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w11-l5-q4',
        prompt: 'Write a mini-presentation outline with three sections and a transition phrase between each.',
        modelAnswer: "Opening: Today I'm going to talk about our video plan. Section 1: what we did last month. Transition: That brings me to what we learned. Section 2: lessons. Transition: Let me give you an example — the kitchen video. Transition: Let's move on to next month. Section 3: the new schedule. Closing: To wrap up…",
      },
    ],
    speaking: {
      prompt: 'Give a two-minute mini-presentation on any work topic with an opening, three sections connected by transitions, and a closing. Pause briefly after each transition phrase.',
      seconds: 120,
    },
    realLife: 'In your next meeting, use "That brings me to…" when you move to a new point.',
    reviewIds: ['en-w11-l4-p3', 'en-w04-l4-p2', 'en-w06-l3-p3'],
    english: {
      examples: [
        { weak: 'And also, and also, and also…', better: "Let's move on to the next point.", note: 'A clean transition replaces repeated "and also".' },
        { weak: 'Okay, next thing, the other thing.', better: 'That brings me to our main challenge.', note: 'Shows the logical link.' },
        { weak: 'Like, for example, um, stuff from before.', better: 'Let me give you an example from the spring campaign.', note: 'Signals a story clearly.' },
      ],
      readAloud:
        "That's where we are today. / That brings me to our main challenge: / time. / Let me give you an example. / Last month, / two videos were late. / Let's move on to / how we can fix that.",
      rewrite: {
        original: 'So that was the results and, um, okay, now the other thing, the, like, problems, and also, um, also the plan, so yeah, next.',
        sample: "Those are the results. That brings me to our main problems. After that, let's move on to the plan.",
      },
    },
  },
];
