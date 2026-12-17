Feature: US-02 Register and log in as a charity
  As a charity
  I want to register and log in as a recipient organisation
  So that I can find and reserve food

  Scenario: AC1 A charity registers with valid details
    Given I am on the charity registration page
    When I register with the username "foodbank" and the email "team@foodbank.test"
    Then a charity account "foodbank" is created
    And I am taken to the charity area

  Scenario: AC2 An email address can only be registered once
    Given an account already exists with the email "team@foodbank.test"
    And I am on the charity registration page
    When I register with the username "second" and the email "team@foodbank.test"
    Then I see the error "already exists"
    And no account "second" is created

  Scenario: AC4 A charity cannot open a donor page
    Given I am logged in as a charity
    When I open the donor area
    Then access is refused
