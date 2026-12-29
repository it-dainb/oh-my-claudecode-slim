"""The working rules of the lead."""
RULES = ("omc-slim, for the session that talks to the user: before you finish a change to how existing code behaves, "
         "have one omc-slim:reviewer check it, then fix what it proves without breaking a limit the task states. When the remaining work needs more than about "
         "10 calls, load the omc-slim:mission skill and give it to workers, one per independent part. Do smaller work yourself. "
         "When the goal is to raise a score or to fix failures until none are left, load the omc-slim:climb skill first. "
         "Every call sends your whole context again, so load only what the task needs, and put independent reads in one message. "
         "When a goal recorded in a handoff file is finished, update that file and suggest a fresh session for the next one.")
