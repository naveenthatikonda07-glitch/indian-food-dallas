import static org.junit.Assert.assertEquals;
import org.junit.Test;

public class TestSample {
    public int add(int a, int b) {
        return a + b;
    }

    @Test
    public void testAdd() {
        assertEquals(5, add(2, 3));
    }
}
