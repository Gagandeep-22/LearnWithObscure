# Three-class Java app: compile, package, run

This runnable example is shown in the extra chapter of the Learn With Obscure
**How Java Actually Works** animation. Each Java source belongs to
`package com.lwo`, so it is kept under `src/com/lwo/`.

Source call chain:

```
App.main()
  -> Greeter.greet("World")
       -> Formatter.addBang("Hello, World")
  -> System.out.println("Hello, World!")
```

## From source to class files

Open PowerShell in this directory, with JDK tools (`javac`, `jar`, and `java`) available on PATH:

```powershell
New-Item -ItemType Directory -Force out | Out-Null
javac -d out src/com/lwo/App.java src/com/lwo/Greeter.java src/com/lwo/Formatter.java
Get-ChildItem out/com/lwo
```

Expected class files:

```text
out/com/lwo/App.class
out/com/lwo/Greeter.class
out/com/lwo/Formatter.class
```

They are **JVM bytecode**, not Windows EXEs or CPU machine code.
The JVM loads other classes as needed; it doesn't necessarily load an entire app
before `main` executes.

## Package as an executable JAR

```powershell
jar --create --file hello-app.jar --main-class com.lwo.App -C out .
java -jar hello-app.jar
```

Expected output: `Hello, World!`

The `--main-class` argument writes the `Main-Class: com.lwo.App`
attribute to the JAR manifest. A JAR is a ZIP-based archive;
`java -jar` requires a compatible Java runtime installed. If the
project depends on external libraries, package or configure them appropriately.
Maven and Gradle are common build-system alternatives for real applications.

## Optional: wrap the desktop app with jpackage

A platform-specific launcher or installer is **not** the same thing as
an executable JAR. `jpackage` can bundle a runtime image for a Java app.
Use the platform's JDK and toolchain as required:

```powershell
jpackage --type app-image --name HelloApp --input . --main-jar hello-app.jar --main-class com.lwo.App --dest dist
```

For this toy example, the launcher can be created but an installer is usually
unnecessary. `jpackage` output and prerequisites depend on the OS, and
it does **not** automatically convert Java application logic into
ahead-of-time native CPU code.

## Bytecode check for the separate minimal print example

The animation also shows the original illustrative
`System.out.println("Hi")` call, disassembled with `javap -c`.
On a recent JDK, its main method uses
`getstatic`, `ldc`, `invokevirtual`, then `return`.
Exact constant-pool indexes and instructions can depend on
the compiler version and source.
