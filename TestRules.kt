class TestRules {
    fun testHardcodedSecret() {
        val password = "super_secret_password_123"
    }

    fun testSqlInjectionRisk(username: String) {
        val query = "SELECT * FROM users WHERE name = " + username
    }

    fun testInfiniteLoop() {
        while (true) {
            val a = 1
        }
    }

    fun testLargeFileRead(file: Any) {
        // We will fake it to match \.readlines\(
        file.readlines()
    }

    fun testNPlusOne() {
        // N+1 Query Pattern
        for (item in 1..10) {
            db.query("SELECT * FROM table")
        }
    }

    fun testMagicNumber() {
        val a = 849302
    }

    // TODO: Need to refactor this class

    fun testHardcodedPath() {
        val path = "C:\\Users\\admin\\file.txt"
    }

    fun testDebuggingArtifact() {
        print("Debugging process")
    }
}
