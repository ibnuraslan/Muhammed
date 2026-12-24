import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 2 — Everyday clarity: routine, work, small talk, places, phone openings. */
export const EN_WEEK_02: Lesson[] = [
  {
    ...META,
    id: 'en-w02-l1',
    week: 2,
    order: 6,
    level: 'intermediate',
    topic: 'Daily life',
    title: 'Describing your daily routine',
    objective: 'Describe your day in a clear order using simple sequence words.',
    minutes: 12,
    prerequisites: ['en-w01-l5'],
    explanation:
      "When you describe a routine, order does most of the work. Sequence words such as 'first', 'after that' and 'by the afternoon' guide the listener through your day. Use the present simple for habits: 'I check', 'I film', 'I reply'. Keep each step to one short sentence.",
    vocab: [
      {
        id: 'en-w02-l1-p1',
        target: 'First thing in the morning, I …',
        meaning: 'Opens a routine with your earliest habit.',
        example: { target: 'First thing in the morning, I check the overnight ad results.', meaning: 'Starting a routine description.' },
      },
      {
        id: 'en-w02-l1-p2',
        target: 'After that, …',
        meaning: 'Moves to the next step without repeating "and then".',
        example: { target: 'After that, I reply to messages from clients.', meaning: 'Sequencing.' },
      },
      {
        id: 'en-w02-l1-p3',
        target: 'By midday, I usually …',
        meaning: 'Marks time and habit together.',
        example: { target: "By midday, I've usually planned the day's posts.", meaning: 'Marking a time point.' },
      },
      {
        id: 'en-w02-l1-p4',
        target: 'Most days, …',
        meaning: 'Says something is typical without claiming it always happens.',
        example: { target: 'Most days, I spend an hour editing video.', meaning: 'Describing a typical habit.' },
      },
      {
        id: 'en-w02-l1-p5',
        target: 'I wrap up the day by …',
        meaning: 'A clear way to describe the end of your day.',
        example: { target: 'I wrap up the day by writing tomorrow\'s to-do list.', meaning: 'Ending the routine.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w02-l1-q1',
        prompt: 'Which sentence describes a habit correctly?',
        options: ['Most days, I am film the property.', 'Most days, I film one or two properties.', 'Most days, I filming properties.'],
        answerIndex: 1,
        explanation: 'Habits use the present simple: I film.',
      },
      {
        kind: 'typed',
        id: 'en-w02-l1-q2',
        prompt: 'Fill the gap: "___ that, I have lunch with my team."',
        answers: ['After'],
      },
      {
        kind: 'match',
        id: 'en-w02-l1-q3',
        prompt: 'Put the routine phrases in time order by matching them to a part of the day.',
        pairs: [
          { left: 'Early morning', right: 'First thing in the morning, I …' },
          { left: 'Late morning', right: 'After that, …' },
          { left: 'Around 12:00', right: 'By midday, I usually …' },
          { left: 'Evening', right: 'I wrap up the day by …' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w02-l1-q4',
        prompt: 'Write five sentences about your weekday routine using at least three sequence phrases.',
        modelAnswer:
          'First thing in the morning, I make coffee and check my messages. After that, I review yesterday\'s ad results. By midday, I usually have a short call with the sales team. Most days, I edit videos in the afternoon. I wrap up the day by planning tomorrow\'s posts.',
      },
    ],
    speaking: {
      prompt: 'Describe a typical weekday from morning to evening in about 60 seconds. Use at least three sequence phrases and pause between steps.',
      seconds: 60,
    },
    realLife: 'Tonight, tell a friend or family member about your day in five short sentences, in order.',
    reviewIds: ['en-w01-l2-p4', 'en-w01-l4-p1'],
    english: {
      examples: [
        { weak: 'And then I eat and then I work and then I go home.', better: 'I have breakfast at eight. After that, I work until five. Then I head home.', note: 'Vary the sequence words and add a time.' },
        { weak: 'I do my stuff in the morning.', better: 'In the morning, I answer emails and plan the posts.', note: "Replace 'my stuff' with the actual tasks." },
        { weak: 'Sometimes always I check ads.', better: 'Most days, I check the ads before nine.', note: "'Most days' is a natural way to describe a habit." },
      ],
      readAloud:
        'First thing in the morning, / I check how last night\'s ads performed. / After that, / I meet the sales team for fifteen minutes. / Most afternoons, / I edit video. / I wrap up the day / by planning tomorrow\'s posts.',
      rewrite: {
        original: 'So in the morning I, like, do emails and stuff and then, um, meetings and things, and then the videos, basically, and then home.',
        sample: 'In the morning, I answer emails and attend meetings. In the afternoon, I edit videos. Then I go home.',
      },
    },
  },
  {
    ...META,
    id: 'en-w02-l2',
    week: 2,
    order: 7,
    level: 'intermediate',
    topic: 'Daily life',
    title: 'Talking about your work',
    objective: 'Explain your role, daily tasks and favourite part of your job in clear sentences.',
    minutes: 13,
    prerequisites: ['en-w02-l1'],
    explanation:
      "People often ask 'So what do you actually do?' A clear answer has three parts: your role, a few concrete tasks, and one detail that shows you care. Avoid job-title lists; describe actions. Concrete verbs such as 'plan', 'film', 'write' and 'track' are easier to picture than 'handle stuff'.",
    vocab: [
      {
        id: 'en-w02-l2-p1',
        target: 'My role is to …',
        meaning: 'States the purpose of your job in one line.',
        example: { target: 'My role is to bring in enquiries for new property projects.', meaning: 'Defining your job.' },
      },
      {
        id: 'en-w02-l2-p2',
        target: 'Day to day, I …',
        meaning: 'Introduces your typical tasks.',
        example: { target: 'Day to day, I plan posts, write captions and track results.', meaning: 'Listing everyday tasks.' },
      },
      {
        id: 'en-w02-l2-p3',
        target: "I'm responsible for …",
        meaning: 'A slightly more formal way to name your duties.',
        example: { target: "I'm responsible for the company's Facebook pages.", meaning: 'Naming a responsibility.' },
        register: 'formal',
      },
      {
        id: 'en-w02-l2-p4',
        target: 'I work closely with …',
        meaning: 'Shows who you collaborate with.',
        example: { target: 'I work closely with the sales team and a freelance designer.', meaning: 'Describing collaboration.' },
      },
      {
        id: 'en-w02-l2-p5',
        target: 'The part I enjoy most is …',
        meaning: 'Adds a personal, positive detail.',
        example: { target: 'The part I enjoy most is seeing a video connect with the right buyers.', meaning: 'Sharing what you like about your work.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w02-l2-q1',
        prompt: 'Which answer to "What do you do?" is clearest?',
        options: [
          'I handle a lot of things, marketing-wise, you know.',
          'I run social media for a real-estate company. Day to day, I plan posts and film short videos.',
          'Marketing. Digital. Social. Many things.',
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w02-l2-q2',
        prompt: 'Fill the gap: "I\'m responsible ___ our video channels."',
        answers: ['for'],
      },
      {
        kind: 'typed',
        id: 'en-w02-l2-q3',
        prompt: 'Fill the gap: "I work closely ___ the design team."',
        answers: ['with'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w02-l2-q4',
        prompt: 'Describe your job in four sentences: role, daily tasks, who you work with, what you enjoy.',
        modelAnswer:
          'My role is to generate interest in new apartment projects. Day to day, I plan content, write ad copy and check performance. I work closely with the sales team. The part I enjoy most is turning a plain listing into a story people want to watch.',
      },
    ],
    speaking: {
      prompt: 'A new colleague asks, "So what exactly do you do?" Answer in about 60 seconds using at least three phrases from this lesson.',
      seconds: 60,
    },
    writing: 'Write a short "About me" line (two sentences) that you could use on a professional profile.',
    realLife: 'Update one professional profile or bio with a clearer two-sentence description of your role (optional).',
    reviewIds: ['en-w01-l5-p2', 'en-w02-l1-p4', 'en-w01-l1-p2'],
    english: {
      examples: [
        { weak: 'I do marketing things for the company.', better: 'I plan and run online campaigns for the company.', note: 'Action verbs make your role visible.' },
        { weak: 'I handle stuff with sales.', better: 'I send qualified leads to the sales team every morning.', note: 'Say exactly what you do and when.' },
        { weak: 'My job is, like, a bit of everything.', better: 'My job covers content, ads and reporting.', note: 'Name the main areas instead of "a bit of everything".' },
      ],
      readAloud:
        "My role is to help our agency / reach serious buyers online. / Day to day, / I plan posts, / write ad copy / and track the results. / The part I enjoy most / is seeing a campaign work.",
      rewrite: {
        original: 'Basically I do, like, the online side, you know, the posts and the ads and all that, for the properties.',
        sample: 'I manage the online marketing for our properties, mainly social posts and ads.',
      },
    },
  },
  {
    ...META,
    id: 'en-w02-l3',
    week: 2,
    order: 8,
    level: 'intermediate',
    topic: 'Daily life',
    title: 'Small talk without fillers',
    objective: 'Hold a short, friendly small-talk exchange using complete answers and follow-up questions.',
    minutes: 13,
    prerequisites: ['en-w02-l2'],
    explanation:
      "Small talk is a simple pattern: answer, add one detail, ask something back. One-word answers can sound cold; long answers with fillers can feel tiring. Aim for two short sentences and a question. It is completely fine to pause before you answer.",
    vocab: [
      {
        id: 'en-w02-l3-p1',
        target: 'How was your weekend?',
        meaning: 'A common, friendly opener on Mondays.',
        example: { target: 'Morning! How was your weekend?', meaning: 'Starting small talk at work.' },
      },
      {
        id: 'en-w02-l3-p2',
        target: 'Not bad at all. I …',
        meaning: 'A relaxed positive answer followed by a detail.',
        example: { target: 'Not bad at all. I went hiking with my cousins.', meaning: 'Answering with a detail.' },
      },
      {
        id: 'en-w02-l3-p3',
        target: 'That sounds …!',
        meaning: 'Shows interest in what the other person said.',
        example: { target: 'That sounds relaxing!', meaning: 'Reacting.' },
      },
      {
        id: 'en-w02-l3-p4',
        target: 'Have you ever …?',
        meaning: 'An easy follow-up question that invites a story.',
        example: { target: 'Have you ever been to the new market downtown?', meaning: 'Continuing the conversation.' },
      },
      {
        id: 'en-w02-l3-p5',
        target: "Anyway, I'd better get back to …",
        meaning: 'Ends small talk politely.',
        example: { target: "Anyway, I'd better get back to my editing. Talk later!", meaning: 'Closing small talk.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w02-l3-q1',
        prompt: '"How was your weekend?" — Which reply follows the answer + detail + question pattern?',
        options: [
          'Fine.',
          'Good. I tried a new restaurant by the beach. How about yours?',
          "It was, like, you know, okay, kind of busy, things like that.",
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w02-l3-q2',
        prompt: 'React with one word: "I went to the mountains." — "That sounds ___!"',
        answers: ['great', 'amazing', 'lovely', 'fun', 'relaxing', 'nice', 'wonderful', 'beautiful', 'fantastic'],
      },
      {
        kind: 'match',
        id: 'en-w02-l3-q3',
        prompt: 'Match each small-talk move to its phrase.',
        pairs: [
          { left: 'Open', right: 'How was your weekend?' },
          { left: 'Answer + detail', right: 'Not bad at all. I …' },
          { left: 'React', right: 'That sounds …!' },
          { left: 'Close', right: "Anyway, I'd better get back to …" },
        ],
      },
    ],
    roleplay: [
      {
        id: 'en-w02-l3-n1',
        speaker: 'Colleague',
        target: 'Hey, good morning! How was your weekend?',
        meaning: 'A colleague starts small talk in the office kitchen.',
        choices: [
          {
            text: 'Not bad at all. I visited my parents and we had a big family lunch. How was yours?',
            meaning: 'Answer, detail, question.',
            next: 'en-w02-l3-n2',
            ok: true,
            feedback: 'Perfect pattern: answer, one detail, question back.',
          },
          {
            text: 'Fine.',
            meaning: 'A one-word answer.',
            next: 'en-w02-l3-n2',
            ok: false,
            feedback: 'Correct but a little cold. Add one detail and ask something back.',
          },
        ],
      },
      {
        id: 'en-w02-l3-n2',
        speaker: 'Colleague',
        target: 'Pretty quiet. I finally watched that documentary about architecture.',
        meaning: 'The colleague shares something.',
        choices: [
          {
            text: 'That sounds interesting! Was it about modern buildings?',
            meaning: 'Reaction plus a follow-up question.',
            next: 'en-w02-l3-n3',
            ok: true,
            feedback: 'Great — you showed interest and invited more.',
          },
          {
            text: 'Oh, okay, yeah, so, like, cool, I guess.',
            meaning: 'Fillers and no real reaction.',
            next: 'en-w02-l3-n3',
            ok: false,
            feedback: "Try a clear reaction ('That sounds interesting!') and a question.",
          },
        ],
      },
      {
        id: 'en-w02-l3-n3',
        speaker: 'Colleague',
        target: 'Mostly, yes. Some amazing towers in Asia. Anyway, are you busy today?',
        meaning: 'The colleague changes topic.',
        choices: [
          {
            text: "Quite busy — I've got two videos to finish. Anyway, I'd better get back to them. Talk later!",
            meaning: 'Clear answer and polite close.',
            next: null,
            ok: true,
            feedback: 'A natural, friendly ending.',
          },
          {
            text: 'Yeah, a lot of stuff, you know, things…',
            meaning: 'Vague and unfinished.',
            next: null,
            ok: false,
            feedback: 'Name one task and close politely.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Answer aloud, as if a colleague asked: "How was your weekend?" Use answer + detail + question. Then answer "Any plans for the week?" the same way.',
      seconds: 45,
    },
    realLife: 'Start one small-talk exchange this week using "How was your weekend?" or "Have you ever…?"',
    reviewIds: ['en-w01-l5-p3', 'en-w01-l4-p4'],
    english: {
      examples: [
        { weak: 'Good.', better: 'Good, thanks. I finally finished a book I started months ago.', note: 'One detail makes small talk warmer.' },
        { weak: 'Yeah, like, the weather is, you know.', better: "The weather's been lovely this week.", note: 'Finish the thought; fillers leave it hanging.' },
        { weak: 'Okay bye.', better: "Anyway, I'd better get back to work. Have a good day!", note: 'A soft closing phrase sounds friendlier.' },
      ],
      readAloud:
        "Morning! / How was your weekend? / Not bad at all. / I took my nephew to the beach. / That sounds lovely! / Anyway, / I'd better get back to my emails.",
      rewrite: {
        original: 'It was okay, I mean, I did, like, nothing much, you know, just stuff at home, yeah.',
        sample: 'It was quiet. I stayed home and caught up on some reading.',
      },
    },
  },
  {
    ...META,
    id: 'en-w02-l4',
    week: 2,
    order: 9,
    level: 'intermediate',
    topic: 'Daily life',
    title: 'Describing places clearly',
    objective: 'Describe a place — your neighbourhood, office or a property — with location, features and feeling.',
    minutes: 13,
    prerequisites: ['en-w02-l3'],
    explanation:
      "A clear place description moves from big to small: where it is, what it has, and how it feels. This order works for your neighbourhood, your office or an apartment you are marketing. Give two or three specific features rather than a long list. End with your personal impression.",
    vocab: [
      {
        id: 'en-w02-l4-p1',
        target: "It's located in/near …",
        meaning: 'States the location first.',
        example: { target: "It's located near the city centre, about ten minutes from the metro.", meaning: 'Giving location.' },
      },
      {
        id: 'en-w02-l4-p2',
        target: 'It has … and …',
        meaning: 'Introduces key features.',
        example: { target: 'It has two bedrooms and a large balcony.', meaning: 'Listing features.' },
      },
      {
        id: 'en-w02-l4-p3',
        target: "It's within walking distance of …",
        meaning: 'Says something is close enough to walk to.',
        example: { target: "It's within walking distance of two schools and a park.", meaning: 'Describing convenience.' },
      },
      {
        id: 'en-w02-l4-p4',
        target: 'It feels …',
        meaning: 'Adds atmosphere or impression.',
        example: { target: 'It feels bright and open, even in winter.', meaning: 'Describing atmosphere.' },
      },
      {
        id: 'en-w02-l4-p5',
        target: 'What I like most about it is …',
        meaning: 'Highlights one personal favourite.',
        example: { target: 'What I like most about it is the quiet street.', meaning: 'Giving a personal opinion.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w02-l4-q1',
        prompt: 'What is a clear order for describing a place?',
        options: ['Feeling → random features → location', 'Location → key features → feeling', 'Price only'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w02-l4-q2',
        prompt: 'Complete: "It\'s within walking ___ of the beach."',
        answers: ['distance'],
      },
      {
        kind: 'typed',
        id: 'en-w02-l4-q3',
        prompt: 'Complete: "It\'s located ___ the main road." (one word meaning close to)',
        answers: ['near', 'by', 'off', 'beside', 'next to', 'close to', 'on'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w02-l4-q4',
        prompt: 'Describe your home area in four sentences: location, two features, feeling, personal favourite.',
        modelAnswer:
          "I live in a residential area in the north of the city. It has a big park and lots of small cafés. It feels calm, especially in the evening. What I like most about it is that I can walk to the gym.",
      },
    ],
    speaking: {
      prompt: 'Describe your neighbourhood or a property you know well for about 60 seconds: location, features, feeling, and what you like most.',
      seconds: 60,
    },
    writing: 'Write a five-sentence description of a real or imagined apartment for a social media post. Avoid "nice" and "good".',
    realLife: 'Next time you walk somewhere familiar, describe it to yourself silently using location → features → feeling.',
    reviewIds: ['en-w02-l2-p2', 'en-w01-l2-p1'],
    english: {
      examples: [
        { weak: "It's a nice place, good area, near stuff.", better: "It's in a quiet area, close to shops and a metro station.", note: 'Specific details replace "nice" and "stuff".' },
        { weak: 'There is many things, like a pool and gym and things.', better: 'There is a pool, a gym and a children\'s play area.', note: 'Complete the list instead of ending with "and things".' },
        { weak: "It's, you know, a good feeling.", better: 'It feels peaceful and safe.', note: 'Name the feeling.' },
      ],
      readAloud:
        "The apartment is located / on a quiet street near the park. / It has three bedrooms / and a sunny kitchen. / It's within walking distance / of a primary school. / It feels warm and welcoming.",
      rewrite: {
        original: "So the flat is, like, near the, you know, the mall and stuff, and it's big and nice, and, um, good light, basically.",
        sample: 'The flat is near the mall. It is spacious and gets a lot of natural light.',
      },
    },
  },
  {
    ...META,
    id: 'en-w02-l5',
    week: 2,
    order: 10,
    level: 'intermediate',
    topic: 'Daily life',
    title: 'Opening a phone call with confidence',
    objective: 'Open and close a short business phone call clearly, and review weeks 1–2.',
    minutes: 14,
    prerequisites: ['en-w02-l4'],
    explanation:
      "Phone calls feel harder because you cannot see faces. A clear structure helps: say who you are, check it is a good time, state your reason, and close politely. Prepare your first two sentences before you dial. Pausing on the phone is fine — a short 'Let me check' covers any silence.",
    vocab: [
      {
        id: 'en-w02-l5-p1',
        target: 'Hello, this is … from …',
        meaning: 'Identifies you and your company at the start of a call.',
        example: { target: 'Hello, this is Rami from Skyline Properties.', meaning: 'Opening a business call.' },
      },
      {
        id: 'en-w02-l5-p2',
        target: 'Is now a good time to talk?',
        meaning: 'Polite check before starting the topic.',
        example: { target: 'Is now a good time to talk, or should I call back later?', meaning: 'Respecting the other person\'s time.' },
      },
      {
        id: 'en-w02-l5-p3',
        target: "I'm calling about …",
        meaning: 'States the reason for the call directly.',
        example: { target: "I'm calling about your enquiry on the two-bedroom apartment.", meaning: 'Giving your reason.' },
      },
      {
        id: 'en-w02-l5-p4',
        target: 'Let me check that for you.',
        meaning: 'Explains a pause while you find information.',
        example: { target: 'Let me check that for you. … Yes, it is still available.', meaning: 'Covering a silence naturally.' },
      },
      {
        id: 'en-w02-l5-p5',
        target: 'Thanks for your time. Have a good day.',
        meaning: 'A clean, polite close.',
        example: { target: "I'll send the details by email. Thanks for your time. Have a good day.", meaning: 'Ending a call.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w02-l5-q1',
        prompt: 'What should usually come right after introducing yourself on a business call?',
        options: ['A long story about the company', 'Is now a good time to talk?', 'The price'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w02-l5-q2',
        prompt: 'Complete: "I\'m calling ___ your message from yesterday."',
        answers: ['about', 'regarding'],
      },
      {
        kind: 'match',
        id: 'en-w02-l5-q3',
        prompt: 'Match each step of a call to a phrase.',
        pairs: [
          { left: 'Identify yourself', right: 'Hello, this is … from …' },
          { left: 'Check timing', right: 'Is now a good time to talk?' },
          { left: 'Give the reason', right: "I'm calling about …" },
          { left: 'Close', right: 'Thanks for your time. Have a good day.' },
        ],
      },
    ],
    roleplay: [
      {
        id: 'en-w02-l5-n1',
        speaker: 'Client',
        target: 'Hello?',
        meaning: 'A client answers your call.',
        choices: [
          {
            text: 'Hello, this is Nadia from Harbour Homes. Is now a good time to talk?',
            meaning: 'Name, company and a timing check.',
            next: 'en-w02-l5-n2',
            ok: true,
            feedback: 'A confident, polite opening.',
          },
          {
            text: "Hi, yeah, so, um, it's about the, like, the apartment thing?",
            meaning: 'No name, vague reason.',
            next: 'en-w02-l5-n2',
            ok: false,
            feedback: 'The client does not know who is calling. Start with your name and company.',
          },
        ],
      },
      {
        id: 'en-w02-l5-n2',
        speaker: 'Client',
        target: 'Yes, I have a few minutes.',
        meaning: 'The client agrees to talk.',
        choices: [
          {
            text: "Great. I'm calling about your enquiry on the apartment in Palm Street.",
            meaning: 'States the reason directly.',
            next: 'en-w02-l5-n3',
            ok: true,
            feedback: 'Direct and specific.',
          },
          {
            text: 'So basically there are many apartments and we have lots of things to show you.',
            meaning: 'Vague, no clear reason.',
            next: 'en-w02-l5-n3',
            ok: false,
            feedback: 'Name the exact reason for your call in one sentence.',
          },
        ],
      },
      {
        id: 'en-w02-l5-n3',
        speaker: 'Client',
        target: 'Oh yes. Is the parking included?',
        meaning: 'The client asks a detail question.',
        choices: [
          {
            text: 'Let me check that for you. … Yes, one parking space is included.',
            meaning: 'Covers the pause naturally, then answers.',
            next: 'en-w02-l5-n4',
            ok: true,
            feedback: "'Let me check that for you' turns silence into professionalism.",
          },
          {
            text: 'Um… um… I think… maybe… like…',
            meaning: 'Filled silence, no answer.',
            next: 'en-w02-l5-n4',
            ok: false,
            feedback: "It's fine not to know immediately. Say 'Let me check that for you' and take your time.",
          },
        ],
      },
      {
        id: 'en-w02-l5-n4',
        speaker: 'Client',
        target: "Perfect. Could you send me the floor plan?",
        meaning: 'The client makes a request.',
        choices: [
          {
            text: "Of course. I'll email it this afternoon. Thanks for your time. Have a good day.",
            meaning: 'Confirms action and closes politely.',
            next: null,
            ok: true,
            feedback: 'Clear commitment and a clean close.',
          },
          {
            text: 'Yeah, sure, okay, so…',
            meaning: 'Unclear commitment, unfinished.',
            next: null,
            ok: false,
            feedback: 'Say when you will send it, then close the call.',
          },
        ],
      },
    ],
    speaking: {
      prompt:
        'Review: in 60 seconds, introduce yourself, describe your typical workday and finish with a clear closing line. Use pauses instead of fillers where you can.',
      seconds: 60,
    },
    realLife: 'Before your next work call, write your first two sentences on a note. Use them and notice how the call starts.',
    reviewIds: ['en-w01-l3-p1', 'en-w02-l1-p2', 'en-w02-l2-p1', 'en-w01-l5-p5'],
    english: {
      examples: [
        { weak: "Hi, it's me, about the thing.", better: "Hi, this is Ali from Bright Media. I'm calling about the video shoot.", note: 'Name, company, reason.' },
        { weak: 'Hold on… um… wait…', better: 'Let me check that for you.', note: 'Explain the silence and it feels natural.' },
        { weak: 'Okay, so, yeah, bye.', better: "I'll send it today. Thanks for your time.", note: 'Confirm the next step, then close.' },
      ],
      readAloud:
        "Hello, / this is Maya from Green Gate Realty. / Is now a good time to talk? / I'm calling about your enquiry / on the villa in Rose Avenue. / Let me check the dates for you.",
      rewrite: {
        original: 'Hi, um, yeah, so I\'m calling because, like, you sent something about the house, I think, and, you know, I wanted to talk about it maybe.',
        sample: "Hi, this is Tariq from Coastline Realty. I'm calling about your message about the house on Cedar Road.",
      },
      selfReview: ['Did I prepare my first two sentences?', 'Did I close with a clear next step?'],
    },
  },
];
