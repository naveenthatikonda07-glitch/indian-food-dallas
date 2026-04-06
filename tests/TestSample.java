import java.io.BufferedReader;
import java.io.FileReader;
import java.io.IOException;
import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;

public class TestSample {
    // SEC001: Hardcoded Secrets
    private static final String API_KEY = "AKIAIOSFODNN7EXAMPLE";
    private static final String PASSWORD = "SuperSecretPassword123";

    // STYLE003: TODO Comment
    // TODO: Remove hardcoded secrets and use environment variables

    // SEC002: SQL Injection Risk
    public String buildQuery(String userId) {
        return "SELECT * FROM users WHERE id = " + userId;
    }

    // PERF002: Large File Read
    public String readEntireFile() throws IOException {
        try (BufferedReader reader = new BufferedReader(new FileReader("data.txt"))) {
            StringBuilder content = new StringBuilder();
            String line;
            while ((line = reader.readLine()) != null) {
                content.append(line).append("\n");
            }
            return content.toString();
        }
    }

    // PERF003: N+1 Query Pattern
    public void nPlusOneQuery(String[] userIds) throws SQLException {
        Connection conn = DriverManager.getConnection("jdbc:sqlite:test.db");
        for (String userId : userIds) {
            Statement stmt = conn.createStatement();
            ResultSet rs = stmt.executeQuery("SELECT * FROM users WHERE id = " + userId);
            // Process result
            rs.close();
            stmt.close();
        }
        conn.close();
    }

    // STYLE001: Long Function (>50 lines)
    public int longFunctionExample() {
        int x = 0;
        x += 1;
        x += 2;
        x += 3;
        x += 4;
        x += 5;
        x += 6;
        x += 7;
        x += 8;
        x += 9;
        x += 10;
        x += 11;
        x += 12;
        x += 13;
        x += 14;
        x += 15;
        x += 16;
        x += 17;
        x += 18;
        x += 19;
        x += 20;
        x += 21;
        x += 22;
        x += 23;
        x += 24;
        x += 25;
        x += 26;
        x += 27;
        x += 28;
        x += 29;
        x += 30;
        x += 31;
        x += 32;
        x += 33;
        x += 34;
        x += 35;
        x += 36;
        x += 37;
        x += 38;
        x += 39;
        x += 40;
        x += 41;
        x += 42;
        x += 43;
        x += 44;
        x += 45;
        x += 46;
        x += 47;
        x += 48;
        x += 49;
        x += 50;
        return x;
    }

    // PERF001: Infinite Loop Risk
    public void infiniteLoop() {
        while (true) {
            // This could run forever
            break; // But we break immediately for testing
        }
    }

    // STYLE002: Magic Number
    public int magicNumberExample() {
        int threshold = 200; // Magic number
        return threshold;
    }

    // Additional method to trigger more rules if needed
    public void anotherMethod() {
        // More code here if needed
    }
}