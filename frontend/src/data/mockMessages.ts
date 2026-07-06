import type { Session } from "../types"

// Sample sessions used to demo the UI without a backend.
export const mockSessions: Session[] = [
  {
    id: "s1",
    title: "First day setup",
    messages: [
      {
        id: "m1",
        role: "user",
        text: "Hi! It's my first day. What do I need to do to get set up?",
      },
      {
        id: "m2",
        role: "assistant",
        text: "Welcome aboard! To get started, complete your profile in the HR portal, enroll in benefits within 30 days, and set up 2FA on your work account. I can also book your onboarding session and schedule your welcome meeting — just ask.",
      },
      {
        id: "m3",
        role: "user",
        text: "Great, please book my onboarding session and set up a kickoff meeting with my manager.",
      },
      {
        id: "m4",
        role: "assistant",
        text: "Here's the onboarding session I'll book, plus a kickoff meeting for your manager to confirm:",
        task: {
          type: "book_onboarding_session",
          title: "Book onboarding session",
          status: "pending",
          fields: [
            { label: "Session type", value: "New Hire Orientation" },
            { label: "Preferred date", value: "2026-07-08" },
            { label: "Preferred time", value: "10:00 AM" },
          ],
        },
      },
      {
        id: "m5",
        role: "assistant",
        task: {
          type: "schedule_meeting",
          title: "Schedule meeting",
          status: "pending",
          fields: [
            { label: "Title", value: "Kickoff with Manager" },
            { label: "Date", value: "2026-07-09" },
            { label: "Time", value: "2:00 PM" },
            { label: "Attendees", value: "You, Priya Nair" },
            { label: "Duration", value: "30 minutes" },
          ],
        },
      },
    ],
  },
  {
    id: "s2",
    title: "Time off & weather",
    messages: [
      {
        id: "m6",
        role: "user",
        text: "What's the weather in Bangalore today?",
      },
      {
        id: "m7",
        role: "assistant",
        text: "Here's the latest weather lookup for you:",
        task: {
          type: "get_weather",
          title: "Weather",
          readOnly: true,
          fields: [
            { label: "Location", value: "Bangalore, IN" },
            { label: "Date", value: "Today" },
            { label: "Conditions", value: "Partly cloudy, 27°C" },
          ],
        },
      },
      {
        id: "m8",
        role: "user",
        text: "Can you request 2 days of leave for me next week?",
      },
      {
        id: "m9",
        role: "assistant",
        text: "Sure — please review and confirm this leave request:",
        task: {
          type: "request_leave",
          title: "Request leave",
          status: "pending",
          fields: [
            { label: "Leave type", value: "Casual Leave" },
            { label: "Start date", value: "2026-07-13" },
            { label: "End date", value: "2026-07-14" },
            { label: "Reason", value: "Personal" },
          ],
        },
      },
    ],
  },
]
