#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>

int main(int argc, char *argv[]) 
{
    //Make sure the user has provided the correct number of arguments
    if (argc != 4) 
    {
        fprintf(stderr, "Please input the full command: ./bmi <weight> <height> <metric|imperial>\n");
        return 1;
    }

    char *end1, *end2;
    double weight = strtod(argv[1], &end1);
    double height = strtod(argv[2], &end2);
    char *unit_str = argv[3];

    //Validate that inputs are actual numbers
    if (end1 == argv[1] || *end1 != '\0' || !isfinite(weight) ||
        end2 == argv[2] || *end2 != '\0' || !isfinite(height)) 
    {
        fprintf(stderr, "Error! weight and height must be valid numbers\n");
        return 1;
    }

    int is_imperial = 0;

    //Check if the unit is either "metric" or "imperial"
    if (strcmp(unit_str, "metric") == 0) 
    {
        is_imperial = 0;
    }
    else if (strcmp(unit_str, "imperial") == 0) 
    {
        is_imperial = 1;
    }
    else 
    {
        fprintf(stderr, "Error! unit must be either 'metric' or 'imperial'.\n");
        return 1;
    }

    //Chceck if weight and height are greater than zero
    if (weight <= 0 || height <= 0) 
    {
        fprintf(stderr, "Error! weight and height must be greater than zero.\n");
        return 2;
    }

    //Calculate BMI based on the unit system
    double bmi = is_imperial ? (703.0 * weight / (height * height)) 
                             : (weight / (height * height));

    //Checking to see what category the living thing falls into based on their BMI
    const char *category;
    if (bmi < 18.5)
    {
          category = "Eattt,You are underweight!!";
    }
    else if (bmi < 25) 
    { 
        category = "You're normal, keep it up!";
    }
    else if (bmi < 30)
    {
        category = "You're overweight, Perhaps a salad?";
    } 
    else 
    {
        category = "You're obese, consider going on TLC my900lbs life";
    }

    //Printing the final result based on the unit system
    if (is_imperial) {
        printf("%g lb, %g in: BMI = %.2f (%s)\n", weight, height, bmi, category);
    } else {
        printf("%g kg, %g m: BMI = %.2f (%s)\n", weight, height, bmi, category);
    }

    return 0;
}