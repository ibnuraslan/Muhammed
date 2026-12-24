import type { Lesson } from '../../types';

const META = {
  track: 'en',
  source: 'Original content written for PROJECT 121',
  license: 'MIT (project licence)',
  revision: 1,
} as const;

/** Week 14 — Interview drills: tell me about yourself, strengths, behavioural answers, questions, mock interview. */
export const EN_WEEK_14: Lesson[] = [
  {
    ...META,
    id: 'en-w14-l1',
    week: 14,
    order: 66,
    level: 'upper-intermediate',
    topic: 'Interview drills',
    title: "'Tell me about yourself'",
    objective: 'Answer the classic opening interview question in about 90 seconds using present → past → future.',
    minutes: 14,
    prerequisites: ['en-w13-l5'],
    explanation:
      "'Tell me about yourself' is not a request for your life story. A clear answer moves from present (your current role) to past (relevant experience) to future (what you want next and why this opportunity fits). Prepare the structure and key points, not a memorised script. The same structure works for networking, podcasts and channel introductions.",
    vocab: [
      {
        id: 'en-w14-l1-p1',
        target: "Currently, I'm …",
        meaning: 'Opens with your present role.',
        example: { target: "Currently, I'm a digital marketing specialist at a property developer.", meaning: 'Present.' },
      },
      {
        id: 'en-w14-l1-p2',
        target: 'Before that, I …',
        meaning: 'Moves to relevant past experience.',
        example: { target: 'Before that, I managed social media for two local agencies.', meaning: 'Past.' },
      },
      {
        id: 'en-w14-l1-p3',
        target: "What I'm looking for now is …",
        meaning: 'States your next goal.',
        example: { target: "What I'm looking for now is a role where I can lead video strategy.", meaning: 'Future.' },
      },
      {
        id: 'en-w14-l1-p4',
        target: "That's why this role interests me.",
        meaning: 'Connects your story to the opportunity.',
        example: { target: "You're expanding your video team. That's why this role interests me.", meaning: 'Connection.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w14-l1-q1',
        prompt: "What is the best structure for 'Tell me about yourself'?",
        options: ['Childhood → school → hobbies', 'Present → past → future', 'Salary expectations first'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w14-l1-q2',
        prompt: 'Complete: "___ that, I worked as a content writer." (earlier)',
        answers: ['Before', 'Prior to'],
      },
      {
        kind: 'typed',
        id: 'en-w14-l1-q3',
        prompt: 'Complete: "What I\'m ___ for now is more responsibility."',
        answers: ['looking'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w14-l1-q4',
        prompt: 'Write your own present → past → future answer (4–6 sentences).',
        modelAnswer: "Currently, I'm a marketing specialist at a real-estate company, where I plan campaigns and produce short videos. Before that, I worked at a small agency, managing pages for local businesses. Along the way, I started my own Facebook video channels, which taught me a lot about audiences. What I'm looking for now is a role focused on video strategy. That's why this role interests me.",
      },
    ],
    speaking: {
      prompt: "Answer 'Tell me about yourself' for 90 seconds using present → past → future. Speak from three keywords, not a script. Finish with a sentence connecting you to the opportunity.",
      seconds: 90,
    },
    realLife: 'Write your three keywords (present / past / future) somewhere handy. Use them at your next networking chance.',
    reviewIds: ['en-w01-l1-p1', 'en-w02-l2-p1', 'en-w11-l2-p1'],
    english: {
      examples: [
        { weak: 'I was born in… then I went to school… then…', better: "Currently, I'm a content marketer in real estate.", note: 'Start with the present.' },
        { weak: 'I did many jobs, a lot of different stuff.', better: 'Before that, I managed social media for two agencies.', note: 'Only the relevant past.' },
        { weak: 'I just want a job.', better: "What I'm looking for now is a role where I can grow into team leadership.", note: 'A specific, positive goal.' },
      ],
      readAloud:
        "Currently, I'm a digital marketer / at a real-estate company. / Before that, / I worked at a small creative agency. / What I'm looking for now / is a role focused on video. / That's why this role interests me.",
      rewrite: {
        original: 'So, um, about me, like, I am, you know, in marketing, I did a lot of stuff before, agencies and things, and now I want, like, something new, maybe bigger, basically.',
        sample: "I'm currently in real-estate marketing. Before that, I worked at two agencies. Now I'm looking for a role with more responsibility for video strategy.",
      },
    },
  },
  {
    ...META,
    id: 'en-w14-l2',
    week: 14,
    order: 67,
    level: 'upper-intermediate',
    topic: 'Interview drills',
    title: 'Strengths and areas for growth',
    objective: 'Describe strengths with evidence and areas for growth honestly and constructively.',
    minutes: 13,
    prerequisites: ['en-w14-l1'],
    explanation:
      "When you describe a strength, give evidence — a short example or what others say. When you describe an area for growth, choose a real one, and explain what you are doing about it. Honest, constructive answers sound more confident than perfect ones. Avoid clichés like 'I'm a perfectionist' unless you can make them specific.",
    vocab: [
      {
        id: 'en-w14-l2-p1',
        target: "I'd say my main strength is …",
        meaning: 'Introduces a strength with confident modesty.',
        example: { target: "I'd say my main strength is turning complex projects into simple stories.", meaning: 'Strength.' },
      },
      {
        id: 'en-w14-l2-p2',
        target: 'Colleagues often tell me I\'m …',
        meaning: 'Supports a strength with others\' feedback.',
        example: { target: "Colleagues often tell me I'm calm under pressure.", meaning: 'Evidence from others.' },
      },
      {
        id: 'en-w14-l2-p3',
        target: "An area I'm working on is …",
        meaning: 'Introduces a growth area positively.',
        example: { target: "An area I'm working on is speaking up earlier in meetings.", meaning: 'Growth area.' },
      },
      {
        id: 'en-w14-l2-p4',
        target: "To improve, I've started …",
        meaning: 'Shows the action you are taking.',
        example: { target: "To improve, I've started preparing one point before every meeting.", meaning: 'Action.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w14-l2-q1',
        prompt: 'Which answer about a growth area is strongest?',
        options: [
          "I don't have any weaknesses.",
          "An area I'm working on is presenting to large groups. To improve, I've started volunteering to lead our weekly update.",
          "I'm bad at everything, honestly.",
        ],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w14-l2-q2',
        prompt: 'Complete: "An area I\'m working ___ is time management."',
        answers: ['on'],
      },
      {
        kind: 'typed',
        id: 'en-w14-l2-q3',
        prompt: 'Complete: "To ___, I\'ve started blocking time for deep work."',
        answers: ['improve'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w14-l2-q4',
        prompt: 'Write one strength (with evidence) and one growth area (with action).',
        modelAnswer: "I'd say my main strength is understanding audiences. For example, I noticed our viewers watched more when we filmed real residents, so we changed our approach. An area I'm working on is speaking more confidently in meetings. To improve, I've started practising short, structured updates every week.",
      },
    ],
    speaking: {
      prompt: 'Answer two interview questions, about one minute each: "What is your greatest strength?" and "What is an area you are working to improve?" Give evidence and actions.',
      seconds: 120,
    },
    realLife: 'Ask a trusted colleague or friend: "What do you think I do well?" Use their words as evidence.',
    reviewIds: ['en-w09-l2-p1', 'en-w05-l5-p2', 'en-w14-l1-p3'],
    english: {
      examples: [
        { weak: "I'm a hard worker and good at everything.", better: "I'd say my main strength is reliability — I've never missed a launch deadline.", note: 'One strength + evidence.' },
        { weak: "My weakness is I'm too perfect.", better: "An area I'm working on is delegating. To improve, I've started sharing editing tasks with a junior colleague.", note: 'Real area + action.' },
        { weak: 'People say I am nice.', better: "Colleagues often tell me I'm the person who explains things clearly.", note: 'Specific feedback.' },
      ],
      readAloud:
        "I'd say my main strength / is understanding what audiences want. / Colleagues often tell me / I notice small details in the data. / An area I'm working on / is presenting to senior managers. / To improve, / I've started rehearsing with a colleague.",
      rewrite: {
        original: 'My strength is, like, I am good with people and stuff, and my weakness, um, maybe I am, you know, too nervous sometimes, I don\'t know, it is fine.',
        sample: "My main strength is building good relationships with clients. An area I'm working on is presenting with confidence, so I've started practising short talks every week.",
      },
    },
  },
  {
    ...META,
    id: 'en-w14-l3',
    week: 14,
    order: 68,
    level: 'upper-intermediate',
    topic: 'Interview drills',
    title: "Behavioural questions: 'Tell me about a time…'",
    objective: 'Answer behavioural questions with a focused story: situation, your role, actions, result, learning.',
    minutes: 15,
    prerequisites: ['en-w14-l2'],
    explanation:
      "Questions like 'Tell me about a time you handled a difficult client' test real experience. Use the four-part story from week 5, but spend most of your time on your own actions. Use 'I' for what you did and 'we' for team results. Finish with what you learned. Prepare three or four flexible stories that can answer many questions.",
    vocab: [
      {
        id: 'en-w14-l3-p1',
        target: 'A good example of that was when …',
        meaning: 'Opens a behavioural answer.',
        example: { target: 'A good example of that was when a client rejected our campaign two days before launch.', meaning: 'Opening.' },
      },
      {
        id: 'en-w14-l3-p2',
        target: 'My role was to …',
        meaning: 'Clarifies your responsibility.',
        example: { target: 'My role was to rework the concept and keep the launch date.', meaning: 'Role.' },
      },
      {
        id: 'en-w14-l3-p3',
        target: 'The steps I took were …',
        meaning: 'Introduces your specific actions.',
        example: { target: 'The steps I took were to call the client, list their concerns and propose two options.', meaning: 'Actions.' },
      },
      {
        id: 'en-w14-l3-p4',
        target: 'What I took away from it was …',
        meaning: 'States the lesson learned.',
        example: { target: 'What I took away from it was the value of checking expectations early.', meaning: 'Learning.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w14-l3-q1',
        prompt: 'Where should you spend most of your time in a behavioural answer?',
        options: ['The background', 'Your own actions', 'Other people\'s mistakes'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w14-l3-q2',
        prompt: 'Complete: "What I took ___ from it was to ask more questions at the start."',
        answers: ['away'],
      },
      {
        kind: 'match',
        id: 'en-w14-l3-q3',
        prompt: 'Match each part of the answer to a phrase.',
        pairs: [
          { left: 'Situation', right: 'A good example of that was when …' },
          { left: 'Your role', right: 'My role was to …' },
          { left: 'Actions', right: 'The steps I took were …' },
          { left: 'Learning', right: 'What I took away from it was …' },
        ],
      },
      {
        kind: 'selfcheck',
        id: 'en-w14-l3-q4',
        prompt: 'Answer in writing: "Tell me about a time you had to meet a tight deadline."',
        modelAnswer: "A good example of that was when a developer asked for a launch video in three days instead of two weeks. My role was to plan and produce it. The steps I took were to simplify the script, film everything in one morning and edit with a template we already had. As a result, we delivered on time, and the client used the video across all their pages. What I took away from it was that a simple, clear idea often works better than a complex one.",
      },
    ],
    speaking: {
      prompt: 'Answer two behavioural questions, about one minute each: "Tell me about a time you solved a problem creatively" and "Tell me about a time you received difficult feedback."',
      seconds: 120,
    },
    writing: 'List four work stories you could adapt to different interview questions (one line each).',
    realLife: 'Add one new work story to your notes each month so you always have recent examples.',
    reviewIds: ['en-w05-l5-p1', 'en-w05-l4-p3', 'en-w05-l1-p3'],
    english: {
      examples: [
        { weak: 'We did many things and the team was great.', better: 'The steps I took were to call the client and propose two alternatives.', note: 'Use "I" for your actions.' },
        { weak: 'It was a long time ago, I don\'t remember, but it was okay.', better: 'A good example of that was last spring, when our main video was rejected.', note: 'Choose a clear, recent example.' },
        { weak: 'And that is all.', better: 'What I took away from it was to confirm expectations in writing.', note: 'End with learning.' },
      ],
      readAloud:
        "A good example of that / was when a client rejected our concept / two days before launch. / My role was to fix it fast. / The steps I took were / to call the client, / list their concerns, / and offer two options. / What I took away from it / was to share drafts earlier.",
      rewrite: {
        original: 'One time, um, there was a problem with a client, like, they were angry about stuff, and we, you know, fixed it, the team, and it was fine after, basically.',
        sample: 'Last year, a client was unhappy with our first draft. I arranged a call, listened to their concerns and delivered a revised version in two days. What I took away from it was to check expectations before starting.',
      },
    },
  },
  {
    ...META,
    id: 'en-w14-l4',
    week: 14,
    order: 69,
    level: 'upper-intermediate',
    topic: 'Interview drills',
    title: 'Asking questions and closing an interview',
    objective: 'Ask thoughtful questions at the end of an interview and close professionally.',
    minutes: 12,
    prerequisites: ['en-w14-l3'],
    explanation:
      "Near the end of most interviews, you will hear 'Do you have any questions for us?' Prepared questions show interest and help you decide if the role suits you. Ask about the work, the team and success — not only about salary in the first meeting. Then close with thanks and a short sentence about your interest.",
    vocab: [
      {
        id: 'en-w14-l4-p1',
        target: 'What does a typical day look like in this role?',
        meaning: 'Asks about daily reality.',
        example: { target: 'What does a typical day look like in this role?', meaning: 'Question about the work.' },
      },
      {
        id: 'en-w14-l4-p2',
        target: 'How do you measure success in this position?',
        meaning: 'Asks about expectations and goals.',
        example: { target: 'How do you measure success in this position after six months?', meaning: 'Question about expectations.' },
      },
      {
        id: 'en-w14-l4-p3',
        target: 'What are the next steps in the process?',
        meaning: 'Asks what happens after the interview.',
        example: { target: 'Thank you. What are the next steps in the process?', meaning: 'Process question.' },
      },
      {
        id: 'en-w14-l4-p4',
        target: "Thank you for your time. I've really enjoyed learning more about …",
        meaning: 'A warm, professional closing.',
        example: { target: "Thank you for your time. I've really enjoyed learning more about your video plans.", meaning: 'Closing.' },
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w14-l4-q1',
        prompt: '"Do you have any questions for us?" Best response?',
        options: ['No.', 'Yes — how do you measure success in this position?', 'When can I take holidays?'],
        answerIndex: 1,
      },
      {
        kind: 'typed',
        id: 'en-w14-l4-q2',
        prompt: 'Complete: "What are the next ___ in the process?"',
        answers: ['steps', 'stages'],
      },
      {
        kind: 'typed',
        id: 'en-w14-l4-q3',
        prompt: 'Complete: "What does a ___ day look like in this role?"',
        answers: ['typical', 'normal', 'usual'],
      },
      {
        kind: 'selfcheck',
        id: 'en-w14-l4-q4',
        prompt: 'Write three questions you would ask at the end of an interview for a marketing role, plus a closing line.',
        modelAnswer: "What does a typical day look like in this role? How do you measure success in this position? What are the biggest challenges the marketing team is facing this year? Closing: Thank you for your time. I've really enjoyed learning more about the team, and I'm very interested in the role.",
      },
    ],
    speaking: {
      prompt: 'Practise the end of an interview for 60–90 seconds: ask three questions (pause as if listening to each answer), then close warmly.',
      seconds: 90,
    },
    realLife: 'Prepare three questions you could ask in any professional meeting where you are the guest.',
    reviewIds: ['en-w10-l5-p2', 'en-w06-l4-p2', 'en-w02-l5-p5'],
    english: {
      examples: [
        { weak: 'No questions, everything is clear.', better: 'Yes, I have a couple. What does a typical day look like in this role?', note: 'Questions show interest.' },
        { weak: 'How much money?', better: 'Could you tell me about the overall package and the next steps?', note: 'Polite and appropriately timed.' },
        { weak: 'Okay, thanks, bye.', better: "Thank you for your time. I've really enjoyed this conversation.", note: 'Warm, professional close.' },
      ],
      readAloud:
        "Yes, / I have a few questions. / What does a typical day look like in this role? / How do you measure success / in the first six months? / Thank you for your time. / I've really enjoyed learning more about the team.",
      rewrite: {
        original: 'Questions? Um, no, I mean, maybe, like, what do I do, every day, the job stuff, and, um, the money, and, okay, thank you, bye.',
        sample: "Yes — what does a typical day look like in this role? And what are the next steps in the process? Thank you for your time.",
      },
    },
  },
  {
    ...META,
    id: 'en-w14-l5',
    week: 14,
    order: 70,
    level: 'upper-intermediate',
    topic: 'Interview drills',
    title: 'Mock interview',
    objective: 'Combine interview skills in a full mock interview with calm, structured answers.',
    minutes: 15,
    prerequisites: ['en-w14-l4'],
    explanation:
      "Today you will put the week together in a mock interview. Take a breath before each answer, use the structures you practised, and remember that short pauses sound thoughtful. If you lose a word, use a recovery phrase and continue. Afterwards, review yourself kindly: what was clear, and what would you like to strengthen?",
    vocab: [
      {
        id: 'en-w14-l5-p1',
        target: 'Let me give you a concrete example.',
        meaning: 'Moves from a general claim to proof.',
        example: { target: 'I enjoy solving problems. Let me give you a concrete example.', meaning: 'Introducing proof.' },
      },
      {
        id: 'en-w14-l5-p2',
        target: "I'd describe my working style as …",
        meaning: 'Describes how you work.',
        example: { target: "I'd describe my working style as organised but flexible.", meaning: 'Working style.' },
      },
      {
        id: 'en-w14-l5-p3',
        target: "I'm particularly proud of …",
        meaning: 'Highlights an achievement with confidence.',
        example: { target: "I'm particularly proud of the neighbourhood series we launched last year.", meaning: 'Achievement.' },
      },
      {
        id: 'en-w14-l5-p4',
        target: "I'd welcome the chance to …",
        meaning: 'Expresses genuine interest formally.',
        example: { target: "I'd welcome the chance to bring that experience to your team.", meaning: 'Interest.' },
        register: 'formal',
      },
    ],
    practice: [
      {
        kind: 'mcq',
        id: 'en-w14-l5-q1',
        prompt: 'The interviewer asks something unexpected. What is a calm first move?',
        options: ["Say 'That's an interesting question' and take a short pause", 'Answer immediately with anything', 'Say you cannot answer'],
        answerIndex: 0,
      },
      {
        kind: 'typed',
        id: 'en-w14-l5-q2',
        prompt: 'Complete: "I\'m particularly ___ of the campaign we ran for the harbour project."',
        answers: ['proud'],
      },
      {
        kind: 'typed',
        id: 'en-w14-l5-q3',
        prompt: 'Complete: "I\'d ___ the chance to work with your team."',
        answers: ['welcome', 'love', 'appreciate', 'value'],
      },
    ],
    roleplay: [
      {
        id: 'en-w14-l5-n1',
        speaker: 'Interviewer',
        target: 'Thanks for coming in. Could you start by telling me a little about yourself?',
        meaning: 'The opening question.',
        choices: [
          {
            text: "Of course. Currently, I'm a marketing specialist in real estate, focusing on video. Before that, I worked at a creative agency. What I'm looking for now is a role where I can lead video strategy.",
            meaning: 'Present → past → future.',
            next: 'en-w14-l5-n2',
            ok: true,
            feedback: 'Clear structure, relevant details, a confident finish.',
          },
          {
            text: 'Well, I was born in a small town, and when I was young I liked drawing, and then in school…',
            meaning: 'Starts with life story.',
            next: 'en-w14-l5-n2',
            ok: false,
            feedback: 'Start with your current role, not your childhood.',
          },
        ],
      },
      {
        id: 'en-w14-l5-n2',
        speaker: 'Interviewer',
        target: "What would you say is your biggest achievement?",
        meaning: 'Asks about an achievement.',
        choices: [
          {
            text: "I'm particularly proud of a neighbourhood video series I proposed. Let me give you a concrete example: one episode about a local market brought in more viewing requests than any ad that month.",
            meaning: 'Achievement with honest, specific evidence.',
            next: 'en-w14-l5-n3',
            ok: true,
            feedback: 'Specific and honest — you described the result without inventing numbers.',
          },
          {
            text: 'Everything I do is a big achievement, honestly. I increased sales by a thousand percent.',
            meaning: 'Vague and exaggerated.',
            next: 'en-w14-l5-n3',
            ok: false,
            feedback: 'Choose one real achievement and describe it honestly.',
          },
        ],
      },
      {
        id: 'en-w14-l5-n3',
        speaker: 'Interviewer',
        target: "Interesting. And how would you handle a disagreement with a manager about a campaign?",
        meaning: 'A situational question.',
        choices: [
          {
            text: "That's a good question. I'd first make sure I understood their view, then share my reasons with evidence. If we still disagreed, I'd suggest a small test to compare both ideas.",
            meaning: 'Calm, structured, collaborative.',
            next: 'en-w14-l5-n4',
            ok: true,
            feedback: 'Thoughtful and constructive — exactly what interviewers look for.',
          },
          {
            text: 'I would just do what I think is right.',
            meaning: 'Uncooperative.',
            next: 'en-w14-l5-n4',
            ok: false,
            feedback: 'Show that you listen, give reasons and look for a fair solution.',
          },
        ],
      },
      {
        id: 'en-w14-l5-n4',
        speaker: 'Interviewer',
        target: 'Great. Do you have any questions for us?',
        meaning: 'The closing question.',
        choices: [
          {
            text: "Yes — how do you measure success in this position? … Thank you. I've really enjoyed learning about the team, and I'd welcome the chance to contribute.",
            meaning: 'A thoughtful question and a warm close.',
            next: null,
            ok: true,
            feedback: 'A strong, professional ending.',
          },
          {
            text: 'No, nothing. Can I go now?',
            meaning: 'Shows little interest.',
            next: null,
            ok: false,
            feedback: 'Prepare at least two questions and close with thanks.',
          },
        ],
      },
    ],
    speaking: {
      prompt: 'Run a full mock interview with yourself: answer "Tell me about yourself", "What is your biggest achievement?" and "Why do you want this role?" — about 40 seconds each. Record privately if you like and review kindly.',
      seconds: 120,
    },
    realLife: 'Ask a friend to play the interviewer for 10 minutes using questions from this week.',
    reviewIds: ['en-w14-l1-p1', 'en-w14-l2-p3', 'en-w14-l3-p3', 'en-w13-l3-p1'],
    english: {
      examples: [
        { weak: 'I am good at things.', better: "I'm good at turning data into content ideas. Let me give you a concrete example.", note: 'Claim + proof.' },
        { weak: 'I work, like, normal.', better: "I'd describe my working style as structured and collaborative.", note: 'Precise adjectives.' },
        { weak: 'I want the job please.', better: "I'd welcome the chance to bring my video experience to your team.", note: 'Confident and specific.' },
      ],
      readAloud:
        "I'd describe my working style / as organised but flexible. / I'm particularly proud / of a video series I proposed last year. / Let me give you a concrete example. / … / I'd welcome the chance / to bring that experience to your team.",
      rewrite: {
        original: 'I am, like, good at work, I think, and I did some things that were, you know, successful, and I would like, um, to work here, maybe, if possible.',
        sample: "I'm a reliable, creative marketer, and I'm particularly proud of the video series I launched last year. I'd welcome the chance to bring that experience here.",
      },
      selfReview: ['Did I start each answer with a clear first sentence?', 'Did I give at least one concrete example?'],
    },
  },
];
