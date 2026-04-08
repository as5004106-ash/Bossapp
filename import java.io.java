import java.io.File;
import java.util.Scanner;

public class FileInformation {
    public static void main(String[] args) {
        Scanner input = new Scanner(System.in);

        // Prompt the user for a file name
        System.out.print("Enter the file name (with path if needed): ");
        String fileName = input.nextLine();

        // Display entered value
        System.out.println("\nYou entered: " + fileName);

        // Create a File object
        File file = new File(fileName);

        // Check if file exists
        if (file.exists()) {
            System.out.println("\nFile Information:");
            System.out.println("File exists: Yes");
            System.out.println("Readable: " + file.canRead());
            System.out.println("Writable: " + file.canWrite());
            System.out.println("Is a directory: " + file.isDirectory());
            System.out.println("Is a regular file: " + file.isFile());
            System.out.println("File size (in bytes): " + file.length());
        } else {
            System.out.println("\nFile does not exist!");
        }

        input.close();
    }
}

