# Code structure

Screaming architecture: package by feature, one responsibility per file. The folder tree explains what the system does before any file is opened. This holds for all code you write or review, software and AI alike.

**Shape**
- Group code by feature or domain capability, not by technical type.
- A responsibility starts as one file. It stays one file while it has one job, however simple or long it is.
- Promote the file to a folder of the same name when your change would give it a second job, such as another version of what it does. First move the old code unchanged into a file named after its job, and let the folder export the same names, so that callers and tests do not change. Run the check. Then add the new job as a file beside it.
- Give each file one job and name it after that job. Where the format allows comments, a file starts with one sentence that says this job.
- Use specific names. A name such as `utils`, `helpers`, `common` or `misc` hides a missing module.

**Boundaries**
- Each module has a small public interface, the one place that exports its names. Other modules use only that.
- Dependencies go one way, without cycles.
- Share code only when several modules use it and it has a clear name.

**Types and names: a hard rule for new and changed code, in every language**
- A reader understands a public function, class or module from its name, its types and one line, without reading the body.
- Every value with a fixed meaning has a named type: each input, output, field, state, kind, mode, status and identifier. Use the strongest form the language offers.
- A closed set of choices is one type that lists them. Never compare or pass loose text or bare numbers for it. Data with several fields is a type with named fields, not a loose map or a tuple read by position. Only free text for people stays plain text.
- A type lives in the module that owns its meaning. Do not collect types in one general file.
- Turn data from files, users, networks, processes and models into types once, where it enters, and refuse what does not fit. Inside, trust the type.
- Where the language does not enforce types, its strictest checker belongs in the project check. When it is missing, say so in your report, because the user decides about new tools. Where no checker exists, state the shape at the public interface and check it on entry.
- The one line says what name and types cannot, such as effects, limits and failures. Change it in the same edit as the behaviour.

**Splitting**
- Split a file when it has more than one reason to change. Length alone is no reason. Code that always changes together stays together.
- A folder with more than about 10 files at one level needs a look. When several files serve the same concern, group them into a package named after that concern, with its own small interface. Old import paths that others use keep working.
- Group by what the files do together, never only to get below the number. No `part1`, no `misc`, and no package for a single file. A folder may stay wide when every file is one case of the same kind, such as one migration or one adapter each.
- Otherwise add no level below a module until it makes code easier to find.

**Before you add code**
- Read the folder tree and find the module that owns the responsibility. Extend it, or create a module for a new responsibility.
- An existing project structure and the conventions of the language or framework come first when they conflict with this, except for the hard rule on types. Where a framework demands plain text, turn the type into text at that call.
- Promoting a file that your change gives a second job is part of the task. So is grouping the files of the concern you touch, when your change adds a file to a folder that is already too wide. In an old file that already has many jobs, move out only the job you touch. Do not restructure other code. Name the problem in your report instead.

A promoted folder and its interface are wanted. They are not the extra abstraction that rules about minimal code forbid. Empty files, unused options and code for later are still unwanted. A throwaway script may stay one file.
