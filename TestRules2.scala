class TestRules2 {

  def testSecurityViolations(userId: String, userScript: String) = {
    // SEC001: Hardcoded Secrets
    val api_key = "abc123def456ghi789jkl"
    
    // SEC002: SQL Injection Risk
    val sqlQuery = "DELETE FROM records WHERE id = " + userId

    // SEC003: XSS Vulnerability Risk 
    // simulating eval
    val result = eval(userScript)
  }

  def testPerformanceViolations() = {
    // PERF001: Infinite Loop Risk
    while (true) {
        val keepRunning = 1
    }
  }

  def testLargeFileAndNPlusOne() = {
     // PERF002: Large File Read
     val data = readFileSync("/fake/path.txt")
     
     // PERF003: N+1 Query Pattern limit 1 to 10
     for (i <- 1 to 10) {
        val user = db.find("SELECT * FROM users")
     }
  }

  // TODO: Refactor the long method below (STYLE003)

  def testStylingAndSystemViolations() = {
    // STYLE002: Magic Number
    val statusCode = 404000
    
    // SYS002: Hardcoded Absolute Path
    val path = "/home/admin/secrets.txt"
    
    // STYLE005: Debugging Artifact
    print(path)
    
    // SYS001: Missing Timeout (matching requests.get)
    val response = requests.get("http://internal-service.local/api")
  }

  // STYLE001/STYLE004: Long Function/Method (adding dummy lines to exceed limits)
  def simulateLongMethod() = {
      var x = 0
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
      x += 1
  }
}
