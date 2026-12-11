package com.lwo;

public class Greeter {
    public static String greet(String name) {
        return Formatter.addBang("Hello, " + name);
    }
}
