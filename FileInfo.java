import java.io.File;
import java.util.Scanner;

public class FileInfo {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);

        System.out.print("Enter the file name (with path if needed): ");
        String filename = sc.nextLine();

        File file = new File(filename);

        // Check if file exists
        if (file.exists()) {
            System.out.println("\nFile Information:");
            System.out.println("-----------------");
            System.out.println("File exists: Yes");
            System.out.println("Readable: " + file.canRead());
            System.out.println("Writable: " + file.canWrite());
            System.out.println("Type: " + (file.isDirectory() ? "Directory" : "File"));
            System.out.println("Length (in bytes): " + file.length());
        } else {
            System.out.println("The file does not exist.");
        }

        sc.close();
    }
}
