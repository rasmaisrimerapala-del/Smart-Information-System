
import java.io.*;
import java.nio.file.*;
import java.util.*;

public class StudentSystem {

    static String FILE = "backend/data/students.csv";

    static class Student {
        String id, name, department, email;
        double gpa;

        Student(String id, String name, String department,
                double gpa, String email) {
            this.id = id;
            this.name = name;
            this.department = department;
            this.gpa = gpa;
            this.email = email;
        }
    }

    static List<Student> load() throws Exception {
        List<Student> list = new ArrayList<>();
        File file = new File(FILE);

        if (!file.exists()) return list;

        for (String line : Files.readAllLines(file.toPath())) {
            String[] p = line.split("\\|", -1);

            if (p.length == 5) {
                list.add(new Student(
                    p[0], p[1], p[2],
                    Double.parseDouble(p[3]), p[4]
                ));
            }
        }
        return list;
    }

    static void save(List<Student> list) throws Exception {
        File file = new File(FILE);
        file.getParentFile().mkdirs();

        try (PrintWriter out = new PrintWriter(file)) {
            for (Student s : list) {
                out.println(s.id + "|" + s.name + "|" +
                    s.department + "|" + s.gpa + "|" + s.email);
            }
        }
    }

    static boolean valid(String value) {
        return value != null &&
            !value.contains("|") &&
            !value.contains("\n") &&
            !value.contains("\r");
    }

    static void printStudent(Student s) {
        System.out.println(
            "{\"id\":\"" + escape(s.id) +
            "\",\"name\":\"" + escape(s.name) +
            "\",\"department\":\"" + escape(s.department) +
            "\",\"gpa\":" + s.gpa +
            ",\"email\":\"" + escape(s.email) + "\"}"
        );
    }

    static String escape(String value) {
        return value.replace("\\", "\\\\")
                    .replace("\"", "\\\"");
    }

    public static void main(String[] args) throws Exception {

        if (args.length == 0) {
            System.out.println("Use add, list, update or delete");
            return;
        }

        List<Student> students = load();

        switch (args[0].toLowerCase()) {

            case "add":
                if (args.length != 6) {
                    System.out.println("Invalid add command");
                    return;
                }

                for (String value : args) {
                    if (!valid(value)) {
                        System.out.println("Invalid character");
                        return;
                    }
                }

                for (Student s : students) {
                    if (s.id.equals(args[1])) {
                        System.out.println("Student ID already exists");
                        return;
                    }
                }

                double gpa = Double.parseDouble(args[4]);

                if (gpa < 0 || gpa > 10) {
                    System.out.println("GPA must be 0 to 10");
                    return;
                }

                students.add(new Student(
                    args[1], args[2], args[3], gpa, args[5]
                ));

                save(students);
                System.out.println("Student added successfully");
                break;

            case "list":
                System.out.println("[");

                for (int i = 0; i < students.size(); i++) {
                    printStudent(students.get(i));
                    if (i < students.size() - 1)
                        System.out.println(",");
                }

                System.out.println("]");
                break;

            case "update":
                if (args.length != 6) {
                    System.out.println("Invalid update command");
                    return;
                }

                for (String value : args) {
                    if (!valid(value)) {
                        System.out.println("Invalid character");
                        return;
                    }
                }

                boolean updated = false;

                for (Student s : students) {
                    if (s.id.equals(args[1])) {
                        double newGpa = Double.parseDouble(args[4]);

                        if (newGpa < 0 || newGpa > 10) {
                            System.out.println("GPA must be 0 to 10");
                            return;
                        }

                        s.name = args[2];
                        s.department = args[3];
                        s.gpa = newGpa;
                        s.email = args[5];
                        updated = true;
                        break;
                    }
                }

                if (updated) {
                    save(students);
                    System.out.println("Student updated successfully");
                } else {
                    System.out.println("Student not found");
                }
                break;

            case "delete":
                if (args.length != 2) {
                    System.out.println("Invalid delete command");
                    return;
                }

                boolean removed = students.removeIf(
                    s -> s.id.equals(args[1])
                );

                if (removed) {
                    save(students);
                    System.out.println("Student deleted successfully");
                } else {
                    System.out.println("Student not found");
                }
                break;

            default:
                System.out.println("Invalid command");
        }
    }
}
