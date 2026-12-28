Feature: US-04 Search and filter available donations
  As a charity
  I want to search and filter available donations by category and location
  So that I can quickly find food we can use

  Background:
    Given these listings exist:
      | category | postcode | status    | hours |
      | Bakery   | CB1 2AB  | Available | 24    |
      | Dairy    | CB4 1XY  | Available | 24    |
      | Bakery   | CB1 3CD  | Reserved  | 24    |
      | Bakery   | CB1 4EF  | Available | -2    |
    And I am logged in as a charity

  Scenario: AC1 Only available listings with a future deadline are shown
    When I open the available donations page
    Then I see 2 listings
    And I do not see the listing at "CB1 3CD"
    And I do not see the listing at "CB1 4EF"

  Scenario: AC2 Filter by category
    When I filter the available donations by the category "Dairy"
    Then I see 1 listings
    And I see the listing at "CB4 1XY"

  Scenario: AC3 No matching donations
    When I filter the available donations by the location "PE1"
    Then I see 0 listings
    And I see the error "No matching donations were found."
